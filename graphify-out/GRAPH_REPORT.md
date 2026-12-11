# Graph Report - Dashboard-SINAN  (2026-12-11)

## Corpus Check
- 80 files · ~451,778 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1186 nodes · 2666 edges · 72 communities (61 shown, 11 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 86 edges (avg confidence: 0.84)
- Token cost: 263,150 input · 0 output

## Community Hubs (Navigation)
- Componentes da interface
- Rótulos TabNet e variáveis
- Testes da interface
- Regras e licenças / DBC
- Testes da API
- Testes da tela Exige atenção
- Catálogo e processamento
- Testes do modo publicado
- SRAG (OpenDataSUS)
- Tela Atualizar dados (capturas)
- Rotas de dados e download
- Fixtures de teste
- Download FTP
- Telas SES-RR e Sobre (capturas)
- Testes de implantação
- Rota Exige atenção
- Consultas DuckDB
- Filtros do painel
- Testes do painel.sh
- Baixar dados e tarefa
- Montagem do app FastAPI
- Publicação Docker e painel.sh
- Indicadores e nomes amigáveis
- Qualidade da notificação
- Benchmark e canal endêmico
- Alerta por município
- Testes de consultas
- Listagem FTP e testes SRAG
- Modos local e publicado
- Cache e registros
- Plano de roadmap e fichas
- Tela Distribuição territorial
- Respostas e erros JSON
- Gravação Parquet
- Testes do histórico do canal
- Canal endêmico (quartis)
- Fase 0 publicação
- Download SRAG resiliente
- Pendências priorizadas
- Referências IBGE/TabNet
- Rotas exportar e registros
- Proteção local (ASGI)
- Conexão DuckDB
- Testes do tema
- Regras do CLAUDE.md
- Contêiner e proxy
- Plano de containerização
- Rotas de variáveis
- Taxa suavizada
- Pedido de atualização
- Rotas das telas de análise
- Semana epidemiológica
- Validação do agravo
- Testes de rotas diversas
- Inicializador local
- Testes atenção no publicado
- Fixtures do modo publicado
- Nível de alerta
- Pasta de dados
- Erros de validação
- Testes do alerta no mapa
- Rotas síncronas e filtros
- Script atualizar_servidor
- Fixture cache limpo
- Subagente scout
- Commits e branches
- Ordenação com desempate
- Regra de não se citar
- Subagentes do projeto
- N10 Acessibilidade
- N22 Impressão
- Pacote dashboard-sinan

## God Nodes (most connected - your core abstractions)
1. `Filtro` - 65 edges
2. `alerta_municipios()` - 31 edges
3. `simular()` - 27 edges
4. `ico()` - 26 edges
5. `_fonte()` - 24 edges
6. `_pedir()` - 23 edges
7. `esc()` - 21 edges
8. `derivar()` - 20 edges
9. `_q()` - 19 edges
10. `atualizar()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `SINAN_HOSTS` --references--> `ProtecaoLocal`  [INFERRED]
  README.md → sinan/api/seguranca.py
- `Modo publicado (SINAN_MODO=publico)` --references--> `ProtecaoLocal`  [EXTRACTED]
  CLAUDE.md → sinan/api/seguranca.py
- `N01 Endereco publico configuravel` --references--> `ProtecaoLocal`  [EXTRACTED]
  docs/analise/2026-11-analise-e-roadmap.md → sinan/api/seguranca.py
- `Caddy com caddy-ratelimit (proxy HTTPS)` --conceptually_related_to--> `ProtecaoLocal`  [EXTRACTED]
  docs/plans/2026-11-17-containerizacao.md → sinan/api/seguranca.py
- `SINAN_HOSTS (domínios aceitos)` --references--> `ProtecaoLocal`  [EXTRACTED]
  docs/plans/2026-11-17-fase-0-publicacao.md → sinan/api/seguranca.py

## Import Cycles
- 3-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/tarefa.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/tarefa.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/meta.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/servicos.py -> sinan/api/__init__.py`

## Hyperedges (group relationships)
- **Propostas para o gerente de UBS** — docs_analise_2026_11_comparacao_painel_ses_rr_indicadores_qualidade, docs_analise_2026_11_comparacao_painel_ses_rr_casos_em_aberto, docs_analise_2026_11_comparacao_painel_ses_rr_tela_esta_semana, docs_analise_2026_11_comparacao_painel_ses_rr_faixa_semanas_incompletas [EXTRACTED 1.00]
- **Subagentes do projeto (scout, builder, reviewer)** — _claude_agents_scout, _claude_agents_builder, _claude_agents_reviewer [INFERRED 0.95]
- **Publicacao so de leitura com numeros agregados** — claude_modo_publicado, docs_analise_2026_11_analise_e_roadmap_modo_publico_so_leitura, docs_analise_2026_11_analise_e_roadmap_lgpd_fichas_individuais, docs_analise_2026_11_analise_e_roadmap_variaveis_sensiveis_municipio, sinan_api_servicos_campos_sensiveis, readme_publicar_com_docker [INFERRED 0.85]
- **Leitura epidemiologica: canal endemico e alertas** — docs_analise_2026_11_analise_e_roadmap_n12_diagrama_controle, docs_analise_2026_11_analise_e_roadmap_n13_alerta_municipio, docs_analise_2026_11_analise_e_roadmap_canal_endemico_quartis, docs_analise_2026_11_analise_e_roadmap_infodengue, readme_tela_exige_atencao [INFERRED 0.75]
- **Rotulos oficiais salvos, amigaveis na exibicao** — claude_rotulos_oficiais_datasus, sinan_rotulos_valor_simples, sinan_rotulos_nome_amigavel, sinan_tabnet, readme_tabnet [EXTRACTED 1.00]
- **Pilha de publicação com Docker na VPS** — docs_plans_2026_11_17_containerizacao_imagem_sinan_painel, docs_plans_2026_11_17_containerizacao_compose_yaml, docs_plans_2026_11_17_containerizacao_caddy, docs_plans_2026_11_17_containerizacao_scripts_painel_sh, docs_plans_2026_11_17_containerizacao_cron_no_host, docs_plans_2026_11_17_containerizacao_vps_prism_ufrr [EXTRACTED 1.00]
- **Contrato de variáveis do modo publicado** — docs_plans_2026_11_17_fase_0_publicacao_sinan_modo_publico, docs_plans_2026_11_17_fase_0_publicacao_sinan_hosts, docs_plans_2026_11_17_fase_0_publicacao_sinan_dados, sinan_config_publico, sinan_config_hosts_publicos, sinan_api_app_criar_app [EXTRACTED 1.00]
- **Fluxo de ingestão do SRAG** — docs_plans_2026_11_23_srag_sivep_gripe_opendatasus, sinan_srag, sinan_processar_derivar, docs_plans_2026_11_23_srag_sivep_gripe_listagem_ftp_json, tests_fixtures_srag_pagina [INFERRED 0.85]
- **Telas de análise compartilham filtros e cartões de indicadores** — docs_analise_capturas_mapa_celular_barra_filtros, docs_analise_capturas_mapa_celular_cartoes_indicadores, docs_analise_capturas_mapa_celular_tela, docs_analise_capturas_perfil_celular_tela [EXTRACTED 1.00]
- **SES-RR Power BI reference panels (arboviroses, malária, SINAN)** — docs_analise_capturas_ses_rr_arboviroses_image, docs_analise_capturas_ses_rr_malaria_image, docs_analise_capturas_ses_rr_sinan_image [INFERRED 0.85]
- **Shared analysis controls across screens (filters, measure toggle, export)** — docs_analise_capturas_visao_geral_celular_filter_bar, docs_analise_capturas_visao_geral_celular_measure_toggle, docs_analise_capturas_visao_geral_celular_export_button, docs_analise_capturas_visao_geral_celular_screen, docs_analise_capturas_variaveis_celular_screen [EXTRACTED 1.00]
- **Layout comum das telas (menu, filtros, aviso, cartoes)** — images_visao_geral_branco_menu_lateral, images_visao_geral_branco_barra_filtros, images_visao_geral_branco_aviso_dados_preliminares, images_visao_geral_branco_cartoes_indicadores [INFERRED 0.85]
- **Mesmas telas nos temas claro e escuro** — images_visao_geral_branco_image, images_visao_geral_preto_image, images_distribuicao_territorial_branco_image, images_distribuicao_territorial_preto_image, images_visao_geral_branco_tema_claro_escuro [EXTRACTED 1.00]

## Communities (72 total, 11 thin omitted)

### Community 0 - "Componentes da interface"
Cohesion: 0.06
Nodes (105): htmlAlertas(), ligarAlertas(), barrasHtml(), erroHtml(), esqueleto(), vazioHtml(), htmlCabecalho(), htmlRodape() (+97 more)

### Community 1 - "Rótulos TabNet e variáveis"
Cohesion: 0.08
Nodes (40): Publico: profissionais de saude e gestores, Dados salvos com rotulos oficiais do DATASUS, TabNet (DATASUS), Variáveis do .def do TabNet que existem nos dados baixados. A posição nesta…, variaveis(), grupo(), _limpar(), nome_amigavel() (+32 more)

### Community 2 - "Testes da interface"
Cohesion: 0.06
Nodes (14): _atencao_js(), _exportados(), _paginas(), parametrize, Path, Interface (web/js): confere que os módulos se encaixam, sem precisar de…, (id, seção) na ordem do menu, lidos de PAGINAS em nucleo/estado.js., test_atencao_e_a_primeira_da_analise() (+6 more)

### Community 3 - "Regras e licenças / DBC"
Cohesion: 0.09
Nodes (33): Regra: so licencas permissivas (sem GPL/AGPL), Metabase, NUMBA_CACHE_DIR=/tmp/numba, njit, pyreaddbc (AGPL, substituido), _blast(), _construir(), dbc_para_dbf() (+25 more)

### Community 4 - "Testes da API"
Cohesion: 0.07
Nodes (6): API do dashboard e proteção do servidor local (sinan/api/)., test_canal_com_faixa_nao_tem_motivo_e_marca_ano_coberto(), test_canal_motivo_poucos_anos_validos(), test_canal_motivo_sem_cobertura(), test_canal_usa_os_7_anos_cobertos_mais_recentes(), _visao_canal()

### Community 5 - "Testes da tela Exige atenção"
Cohesion: 0.19
Nodes (29): _canal(), _item(), _pedir(), Tela "Exige atenção esta semana": ``servicos.atencao`` e a rota…, Agravos sem dado real. Cada um: data, cobertos, disp, canal ((q1, q3), motivo…, simular(), test_atencao_arquivo_vazio_de_agravo_todos_casos(), test_atencao_cache_separa_os_recortes() (+21 more)

### Community 6 - "Catálogo e processamento"
Cohesion: 0.16
Nodes (27): Agravo, obter(), Catálogo dos agravos disponíveis no FTP do SINAN. Para cada código de arquivo…, _conversor(), _datas(), derivar(), idade_em_anos(), _mapear() (+19 more)

### Community 7 - "Testes do modo publicado"
Cohesion: 0.07
Nodes (4): parametrize, Modo publicado (SINAN_MODO=publico): domínio configurável e só leitura., test_publico_consultas_agregadas_funcionam(), test_publico_sem_fichas()

### Community 8 - "SRAG (OpenDataSUS)"
Cohesion: 0.09
Nodes (28): Array, ChunkedArray, OpenDataSUS (dataset srag-2019-a-2026), ParquetFile, _data(), ler_listagem(), listar(), _lotes() (+20 more)

### Community 9 - "Tela Atualizar dados (capturas)"
Cohesion: 0.10
Nodes (26): Captura Atualizar dados (celular), Explicação em 3 passos (internet, filtra, offline), Seletor de download (UFs, anos, agravos), Tela Atualizar dados, Captura Atualizar dados (tema claro), Captura Atualizar dados (tema escuro), Botões de exportação (Excel, CSV), Captura Dados e exportação (celular) (+18 more)

### Community 10 - "Rotas de dados e download"
Cohesion: 0.13
Nodes (25): post, api_atualizar(), api_dados(), api_listar_ftp(), api_remover(), api_status(), PedidoRemover, get (+17 more)

### Community 11 - "Fixtures de teste"
Cohesion: 0.13
Nodes (23): MonkeyPatch, amostra_srag(), cliente(), cliente_local_com_srag(), dados_com_srag(), dados_srag(), dados_teste(), escrever_amostra_srag() (+15 more)

### Community 12 - "Download FTP"
Cohesion: 0.12
Nodes (22): Aviso, _ano(), baixar_arquivo(), _conectar(), ErroGravacao, _listar_sinan(), Path, Download dos arquivos .dbc do FTP do DATASUS. (+14 more)

### Community 13 - "Telas SES-RR e Sobre (capturas)"
Cohesion: 0.16
Nodes (24): SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards), SES-RR Malaria Monitoring Panel (Power BI: KPI tiles, sociodemographics, epi-week bars, timeline, municipality map + table), SES-RR SINAN Notifications Panel (Power BI: epi-week bars, sex donut, age pyramid, coded classification bars), Sobre os dados screenshot (mobile), Light and dark theme variants, Responsive mobile layout (stacked filters, hamburger menu), Sobre os dados screen, Sidebar navigation (Análise / Gestão) with Claro/Escuro theme switch (+16 more)

### Community 14 - "Testes de implantação"
Cohesion: 0.14
Nodes (20): SEM_BASH_FLOCK, SEM_DOCKER, _alvos(), compose(), _compose_config(), _estagio_final(), CompletedProcess, fixture (+12 more)

### Community 15 - "Rota Exige atenção"
Cohesion: 0.09
Nodes (24): api_atencao(), Filtros, get, atencao(), atencao_item(), canal_endemico(), filtro_da_serie(), _item_sem_nivel() (+16 more)

### Community 16 - "Consultas DuckDB"
Cohesion: 0.22
Nodes (23): Todos os municípios da área (inclusive os sem casos), com casos e incidência., tabela_municipios(), anos(), contagem(), _fonte(), municipios_da_uf(), piramide(), por_ano() (+15 more)

### Community 17 - "Filtros do painel"
Cohesion: 0.15
Nodes (20): nome(), anos(), area_base(), Contexto, lista(), Request, Filtros do painel: lê os parâmetros da URL e monta o ``consultas.Filtro``. As…, Filtro da consulta + área usada no cálculo da população (UFs). (+12 more)

### Community 18 - "Testes do painel.sh"
Cohesion: 0.13
Nodes (15): _em_ordem(), Projeto, CompletedProcess, fixture, Path, scripts/painel.sh com um docker e um git falsos (anotam as chamadas num…, _saida(), test_atualizar_dados_sem_imagem() (+7 more)

### Community 19 - "Baixar dados e tarefa"
Cohesion: 0.14
Nodes (18): _anos(), main(), Baixa e trata os dados do SINAN pelo terminal (precisa de internet). Sem…, limpar(), estado(), _executar(), iniciar(), Download e processamento em segundo plano (só um por vez). A interface… (+10 more)

### Community 20 - "Montagem do app FastAPI"
Cohesion: 0.14
Nodes (13): Exception, FastAPI, ArquivosInterface, criar_app(), Monta a aplicação: rotas da API, erros, arquivos da interface e proteção local., Arquivos da pasta web/ sempre conferidos com o servidor ("no-cache"). A…, Servidor local do dashboard: entrega a interface (pasta web/) e uma API JSON.…, ErroUsuario (+5 more)

### Community 21 - "Publicação Docker e painel.sh"
Cohesion: 0.21
Nodes (18): Atualizacao semanal por cron, Caddy (proxy HTTPS), Copias de seguranca: so o .env, Publicar com Docker (Compose), SINAN_HOSTS, ajuda(), avisar_endereco(), cmd_atualizar_dados() (+10 more)

### Community 22 - "Indicadores e nomes amigáveis"
Cohesion: 0.14
Nodes (17): contagem(), incidencia_disponivel(), indicadores(), Troca os rótulos de "sem resposta" por "Não informado" e soma os que viraram…, Números do topo das telas: notificações, casos, incidência, letalidade..., A população do denominador é a total do município, por residência: não vale com…, A suavização também precisa da população de toda a área: não vale com município…, simplificar() (+9 more)

### Community 23 - "Qualidade da notificação"
Cohesion: 0.16
Nodes (18): anos_sem_coluna(), colunas(), _data_sql(), qualidade(), Expressão SQL que vira DATE ou NULL (coluna de texto ``DT_*``; só nomes de…, Anos cujo arquivo Parquet não tem a coluna (lê só o esquema)., Notificações dentro do prazo, entre as fichas com as duas datas válidas (ver…, dados_qualidade() (+10 more)

### Community 24 - "Benchmark e canal endêmico"
Cohesion: 0.12
Nodes (19): Benchmark de referências (TabNet, InfoDengue, Painel MS, Metabase, Power BI), Canal endemico por quartis, InfoDengue (Fiocruz/FGV), N12 Diagrama de controle (canal endemico), N13 Nível de alerta por município, N14 Estimativa do atraso (descartada), N14 Estimativa das últimas semanas (descartada), N18 Varios municipios e regionais de saude (+11 more)

### Community 25 - "Alerta por município"
Cohesion: 0.22
Nodes (18): alerta_municipios(), (semana de referência, nível de cada município da área); ``alerta`` None quando…, _alerta(), _hist(), _Mundo, Dados sintéticos no lugar das consultas: {cod6: uf}, casos por (cod6, ano_epi,…, test_alerta_semana_53_pega_o_ano_seguinte(), test_alerta_so_com_o_ano_da_semana_no_filtro() (+10 more)

### Community 26 - "Testes de consultas"
Cohesion: 0.17
Nodes (18): classificacao_disponivel(), em_aberto_60(), ``None`` sem fichas nos anos; ``False`` se o agravo não tem classificação…, Fichas sem classificação final há mais de 60 dias na ``referencia`` (não lê…, _deng_sintetico(), Filtros e consultas DuckDB (sinan/consultas.py)., Parquet de DENG sem dado real: linhas = (ano, situacao, dias desde a…, test_classificacao_sem_fichas() (+10 more)

### Community 27 - "Listagem FTP e testes SRAG"
Cohesion: 0.19
Nodes (16): listar_ftp(), Lista os arquivos do SINAN (FTP) e do SRAG (OpenDataSUS) e salva a listagem…, _disco_em_uso(), _falha(), SRAG do SIVEP-Gripe (sinan/srag.py): conversão para o formato do painel., _salvar_listagem(), test_atualizar_nao_usa_lista_antiga_quando_o_disco_falha(), test_erro_ao_gravar_a_listagem_tambem_e_erro_de_disco() (+8 more)

### Community 28 - "Modos local e publicado"
Cohesion: 0.16
Nodes (18): Modo local (Windows, .bat, offline), Modo publicado (SINAN_MODO=publico), Fase 0 revisada (pré-requisitos de publicação), Fase 0 revisada, Privacidade/LGPD: fichas nunca saem do servidor, N03' Modo publico so de leitura, N01 Endereco publico configuravel, N02 Login e perfis (fora do escopo) (+10 more)

### Community 29 - "Cache e registros"
Cohesion: 0.15
Nodes (13): Cache so com resultados agregados, memo(), Cache dos resultados agregados, invalidado quando os dados mudam., Data do inventário: muda sempre que um arquivo é baixado ou removido., Devolve o valor guardado para ``chave`` ou calcula e guarda (LRU)., _versao(), _csv(), DataFrame (+5 more)

### Community 30 - "Plano de roadmap e fichas"
Cohesion: 0.15
Nodes (17): Plano: análise e roadmap de features, Benchmark (TabNet/TabWin, InfoDengue, painel arboviroses MS, Metabase, Power BI), Dois modos de uso (local e publicado), Fichas N01..N22 de novas funcionalidades, Tabela de riscos de publicação por rota, compose.yaml (serviços painel, atualizar, proxy), Plano: Fase 0 publicação só de leitura, Contorno do mapa sem cópias por combinação (N04) (+9 more)

### Community 31 - "Tela Distribuição territorial"
Cohesion: 0.20
Nodes (17): Distribuicao territorial (tema claro) screenshot, Mapa do municipio (Incidencia / Casos confirmados), Painel lateral do municipio com botao Ver perfil dos casos, Tabela Municipios selecionados (busca e exportacao), Tela Distribuicao territorial (Mapa e municipios), Distribuicao territorial (tema escuro) screenshot, Aviso de dados preliminares do ano corrente, Barra de filtros (Agravo, Periodo, Municipio, Contar por, Mais filtros) (+9 more)

### Community 32 - "Respostas e erros JSON"
Cohesion: 0.16
Nodes (14): Response, anexo(), _converter(), erro(), json_resp(), DataFrame, Respostas JSON e erros com mensagem para mostrar na tela., Tipos do pandas/numpy que o json não conhece. (+6 more)

### Community 33 - "Gravação Parquet"
Cohesion: 0.16
Nodes (16): anos_notificacao_cobertos(), Anos de notificação do inventário que têm todas as ``ufs`` (ou ``BR``), em…, caminho_parquet(), gravar_parquet(), DataFrame, Grava os lotes ``(bruto, para_derivar)`` no Parquet do agravo/ano. Devolve o…, _tabela_arrow(), processar() (+8 more)

### Community 34 - "Testes do histórico do canal"
Cohesion: 0.25
Nodes (15): anos_do_canal(), Anos do histórico de cada série, marcando os epidêmicos; só séries com anos…, _t(), test_agravo_raro_mediana_zero_nao_exclui(), test_ano_coberto_sem_registro_vale_zero(), test_cada_municipio_usa_a_sua_cobertura(), test_dois_anos_atipicos(), test_exclui_ano_epidemico() (+7 more)

### Community 35 - "Canal endêmico (quartis)"
Cohesion: 0.21
Nodes (14): anos_epi_cobertos(), faixa_esperada(), Quartis (lineares) dos casos por semana nos anos usados de cada série; semana…, Anos epidemiológicos Y com Y e Y+1 baixados (parte dos casos de Y chega em…, test_ano_epi_precisa_do_ano_seguinte(), test_ano_sem_arquivo_nao_e_coberto(), test_contagem_do_alerta_exclui_so_descartados(), test_data_referencia_usa_a_ultima_notificacao() (+6 more)

### Community 36 - "Fase 0 publicação"
Cohesion: 0.18
Nodes (13): Painel SINAN: análise e roadmap, Cron semanal com baixar_dados.py, Medição com dengue de Roraima no modo publicado, Modo local (dois cliques, offline), Modo público só leitura (SINAN_MODO=publico), N02 Login e perfis de acesso, N03 Área aberta só com números agregados, N06 Atualização agendada (substituída por cron) (+5 more)

### Community 37 - "Download SRAG resiliente"
Cohesion: 0.18
Nodes (10): OSError, baixar(), Path, Baixa o Parquet do SRAG; só fica com o nome final quando chega inteiro., Resposta falsa do urllib: entrega ``partes`` e depois levanta ``erro`` (se…, _Resposta, test_atualizar_srag_usa_o_caminho_proprio(), test_baixar_completo() (+2 more)

### Community 38 - "Pendências priorizadas"
Cohesion: 0.20
Nodes (12): Corte 'menos de 5' (descartado), N11 Variacao em relacao ao ano anterior, N13 Nivel de alerta por municipio, N17 Link com os filtros, Pendencias por prioridade (P0-P5), Comparacao com a SES-RR, Dashboard SINAN, IBGE: municipios, populacao e malha (pasta referencia) (+4 more)

### Community 39 - "Referências IBGE/TabNet"
Cohesion: 0.26
Nodes (11): FTP, baixar(), baixar_json(), gerar_mapa(), gerar_municipios(), gerar_populacao(), gerar_tabnet(), Gera os arquivos da pasta ``referencia/`` (uso do desenvolvedor). Esses… (+3 more)

### Community 40 - "Rotas exportar e registros"
Cohesion: 0.24
Nodes (12): api_exportar(), api_registros(), Filtros, ge, get, Query, Request, nomes_municipios() (+4 more)

### Community 41 - "Proteção local (ASGI)"
Cohesion: 0.24
Nodes (6): ASGIApp, Receive, Scope, Send, ProtecaoLocal, Middleware ASGI que recusa pedidos que não vieram do próprio dashboard. -…

### Community 42 - "Conexão DuckDB"
Cohesion: 0.24
Nodes (10): DuckDBPyConnection, data_referencia(), A mais antiga entre a data dos arquivos e a última notificação (a que existir)., conexao(), _conexao_base(), date, Banco em memória com as tabelas de referência, criado uma única vez., Um cursor por thread, todos ligados ao mesmo banco (o servidor atende em várias… (+2 more)

### Community 43 - "Testes do tema"
Cohesion: 0.31
Nodes (7): contraste(), _luz(), parametrize, Contraste das cores do tema (fórmula da WCAG), nos temas claro e escuro., test_contraste_do_texto(), test_contraste_dos_graficos(), test_formula_de_contraste()

### Community 44 - "Regras do CLAUDE.md"
Cohesion: 0.25
Nodes (9): Subagente builder (implementação), Subagente reviewer (revisão), CLAUDE.md (regras do projeto), Variaveis sensiveis ocultas no recorte por municipio, Casos em aberto há mais de 60 dias, Indicadores de qualidade da notificação por unidade, Recorte por unidade notificadora (ID_UNIDADE), Supressão de contagens pequenas (< 5) (+1 more)

### Community 45 - "Contêiner e proxy"
Cohesion: 0.33
Nodes (8): Healthcheck via /api/meta, Logs json-file com tamanho limitado, Rede interna sem saída para a internet, Serviço atualizar (perfil ferramentas, pull_policy never), Serviço painel (Uvicorn, rede interna), Serviço proxy (Caddy, portas 80/443), Imagem sinan-painel:atual (Dockerfile), FTP do DATASUS (SINAN/DADOS, FINAIS e PRELIM)

### Community 46 - "Plano de containerização"
Cohesion: 0.33
Nodes (9): Plano: containerização do painel publicado, Caddy com caddy-ratelimit (proxy HTTPS), Atualização semanal por cron no host, Limite de 100 pedidos /api/* por 10 s por IP, scripts/atualizar_servidor.sh, scripts/painel.sh (gerenciamento na VPS), Trava /dados/.atualizando com flock, VPS do grupo PRISM/UFRR (+1 more)

### Community 47 - "Rotas de variáveis"
Cohesion: 0.22
Nodes (9): api_variaveis(), api_variavel(), Filtros, ge, get, Query, Request, lista_variaveis() (+1 more)

### Community 48 - "Taxa suavizada"
Cohesion: 0.36
Nodes (8): Incidência por 100 mil hab./ano suavizada pelo método bayesiano empírico…, taxa_suavizada(), parametrize, test_puxa_municipio_pequeno_para_a_media(), test_sem_casos_na_area_da_zero(), test_sem_populacao_fica_vazio_e_nao_entra_na_media(), test_sem_populacao_valida(), test_variancia_pequena_vira_a_media()

### Community 49 - "Pedido de atualização"
Cohesion: 0.39
Nodes (4): BaseModel, field_validator, PedidoAtualizar, ValueError

### Community 50 - "Rotas das telas de análise"
Cohesion: 0.46
Nodes (7): api_mapa(), api_perfil(), api_qualidade(), api_visao(), Filtros, get, Telas de análise: visão geral, mapa e perfil dos casos.

### Community 51 - "Semana epidemiológica"
Cohesion: 0.29
Nodes (8): date, Semana epidemiológica (domingo a sábado) que contém ``data`` menos 7 dias: já…, Todos os anos de notificação em que caem fichas da semana estão baixados., semana_coberta(), semana_referencia(), parametrize, test_semana_coberta(), test_semana_referencia()

### Community 52 - "Validação do agravo"
Cohesion: 0.25
Nodes (8): AgravoInvalido, Código de agravo fora do formato ou sem dados baixados., tem_dados(), validar_agravo(), parametrize, test_agravo_sem_dados(), test_codigo_de_agravo_invalido(), test_codigo_valido_vira_maiusculo()

### Community 53 - "Testes de rotas diversas"
Cohesion: 0.25
Nodes (8): parametrize, test_exportar(), test_mapa_sem_incidencia_quando_filtro_nao_combina(), test_mapa_sem_suavizada_quando_filtro_nao_combina(), test_paineis(), test_remover_valida_itens(), test_topo_sem_incidencia_na_contagem_por_notificacao(), test_validacao_em_portugues()

### Community 54 - "Inicializador local"
Cohesion: 0.43
Nodes (6): abrir_quando_pronto(), main(), porta_livre(), Abre o dashboard no navegador (funciona sem internet)., migrar_arquivos(), Atualiza Parquets gravados pela versão 1.0 para os nomes de colunas atuais.

### Community 55 - "Testes atenção no publicado"
Cohesion: 0.33
Nodes (7): _dois_acima(), test_atencao_publico_com_municipio_sem_sensiveis(), test_atencao_publico_municipio_oculta_pendencias_sem_historico(), test_atencao_publico_oculta_contagens_municipais(), test_atencao_publico_ordem_nao_entrega_numeros(), test_atencao_publico_sem_srag(), usefixtures

### Community 56 - "Fixtures do modo publicado"
Cohesion: 0.40
Nodes (5): cliente_publico(), cliente_publico_com_srag(), municipio(), fixture, Um município da amostra com casos.

### Community 57 - "Nível de alerta"
Cohesion: 0.50
Nodes (4): nivel_alerta(), Series, acima" (casos > q3), "abaixo" (casos < q1) ou "dentro" da faixa histórica., test_nivel_alerta()

### Community 58 - "Pasta de dados"
Cohesion: 0.50
Nodes (4): _pasta_dados(), Path, Pasta dos dados: ``SINAN_DADOS`` ou ``dados/`` dentro do projeto., test_pasta_de_dados_pelo_ambiente()

### Community 59 - "Erros de validação"
Cohesion: 0.67
Nodes (3): RequestValidationError, _mensagem_validacao(), Erros de validação do FastAPI em português e numa linha só.

### Community 60 - "Testes do alerta no mapa"
Cohesion: 0.67
Nodes (3): _alerta_falso(), test_mapa_traz_alerta(), test_mapa_publico_nao_mostra_contagem_semanal()

## Ambiguous Edges - Review These
- `Variaveis sensiveis ocultas no recorte por municipio` → `Supressão de contagens pequenas (< 5)`  [AMBIGUOUS]
  docs/analise/2026-11-comparacao-painel-ses-rr.md · relation: conceptually_related_to
- `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)` → `Measure toggle (Confirmados / Prováveis / Notificações)`  [AMBIGUOUS]
  docs/analise/capturas/ses-rr-arboviroses.png · relation: conceptually_related_to
- `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)` → `Painel lateral do municipio com botao Ver perfil dos casos`  [AMBIGUOUS]
  images/distribuicao territorial branco.png · relation: conceptually_related_to

## Knowledge Gaps
- **61 isolated node(s):** `SEXOS`, `CFG`, `graficos`, `COLUNAS`, `atualizar_servidor.sh script` (+56 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **11 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `Variaveis sensiveis ocultas no recorte por municipio` and `Supressão de contagens pequenas (< 5)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)` and `Measure toggle (Confirmados / Prováveis / Notificações)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)` and `Painel lateral do municipio com botao Ver perfil dos casos`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `Plano: SRAG (SIVEP-Gripe) no modo local` connect `Plano de roadmap e fichas` to `Benchmark e canal endêmico`, `SRAG (OpenDataSUS)`, `Fase 0 publicação`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Why does `Modo publicado (SINAN_MODO=publico)` connect `Modos local e publicado` to `Proteção local (ASGI)`, `Regras do CLAUDE.md`, `Contêiner e proxy`, `Baixar dados e tarefa`, `Publicação Docker e painel.sh`?**
  _High betweenness centrality (0.042) - this node is a cross-community bridge._
- **Why does `Painel SINAN: análise e roadmap` connect `Fase 0 publicação` to `Benchmark e canal endêmico`, `Plano de containerização`, `Plano de roadmap e fichas`?**
  _High betweenness centrality (0.026) - this node is a cross-community bridge._
- **What connects `SEXOS`, `CFG`, `graficos` to the rest of the system?**
  _61 weakly-connected nodes found - possible documentation gaps or missing edges._