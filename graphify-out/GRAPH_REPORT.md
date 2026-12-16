# Graph Report - Dashboard-SINAN  (2026-12-16)

## Corpus Check
- 44 files · ~485,922 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1369 nodes · 2983 edges · 80 communities (68 shown, 12 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 94 edges (avg confidence: 0.84)
- Token cost: 112,596 input · 0 output

## Community Hubs (Navigation)
- Componentes da interface
- Inicializador e catálogo de agravos
- Testes do painel.sh
- Indicadores do topo
- Canal endêmico e alerta
- Testes da interface
- Filtros e cache da API
- Testes de implantação
- Testes da API
- Descompressor DBC
- Montagem do app FastAPI
- Testes da tela Exige atenção
- Conexão e classificação DuckDB
- Testes do modo publicado
- Tela Atualizar dados (capturas)
- Fixtures de teste
- Telas SES-RR (capturas)
- Rotas da API (pacote)
- Rota Exige atenção
- Script painel.sh
- SRAG (OpenDataSUS)
- Rotas de dados e download
- Plano de containerização
- Rótulos e nomes amigáveis
- Baixar dados pelo terminal
- Regras do CLAUDE.md
- Qualidade da notificação
- Agravos e UFs do site
- Tela Distribuição territorial
- Listagem FTP e testes SRAG
- Rotas exportar e registros
- Testes das faixas do mapa
- Histórico do canal endêmico
- Proteção local (ASGI)
- Testes do link com filtros
- Benchmark e InfoDengue
- Pendências priorizadas
- Testes comparar canal
- Testes consultar DNS
- Roadmap e modos
- Plano de roadmap e fichas
- Referências IBGE/TabNet
- Rotas das telas de análise
- Listagem OpenDataSUS
- Inventário de arquivos
- Testes do tema
- Issue #30 canal endêmico
- Taxa suavizada
- Cobertura e processamento SRAG
- Download FTP
- Testes de download
- Consulta DNS
- Testes de rotas diversas
- Fase 0 publicação
- Comparar canal com Ministério
- Pipeline de atualização
- Testes atenção no publicado
- Logo do painel
- Serviços do compose
- Data de referência
- Release v0.1.0-pilot
- Cache memo
- Testes do menu
- Fixtures do modo publicado
- Pasta de dados
- Testes atenção (JS)
- Testes de imports
- Subagentes do projeto
- Testes do alerta no mapa
- Script atualizar_servidor
- Fixture cache limpo
- Ordenação com desempate
- Subagente scout
- N10 Acessibilidade
- N22 Impressão
- ProtecaoLocal (doc)
- Tela Exige atenção (doc)
- Pacote dashboard-sinan
- Request
- Series

## God Nodes (most connected - your core abstractions)
1. `Filtro` - 68 edges
2. `alerta_municipios()` - 31 edges
3. `_linha()` - 29 edges
4. `simular()` - 27 edges
5. `_fonte()` - 26 edges
6. `ico()` - 26 edges
7. `_pedir()` - 23 edges
8. `derivar()` - 20 edges
9. `_q()` - 20 edges
10. `esc()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Instruções do projeto (CLAUDE.md)` --semantically_similar_to--> `Receita: nova rota (ROUTERS, ctx: Filtros) e nova tela (PAGINAS, MONTADORES)`  [INFERRED] [semantically similar]
  CLAUDE.md → README.md
- `SINAN_MODO=publico (modo publicado)` --references--> `publico()`  [EXTRACTED]
  docs/plans/2026-11-17-fase-0-publicacao.md → sinan/config.py
- `test_canal_usa_os_7_anos_cobertos_mais_recentes()` --indirect_call--> `por_semana()`  [INFERRED]
  tests/test_api.py → sinan/consultas.py
- `Supressão de contagens menores que 5 (item 29, #53)` --semantically_similar_to--> `Variáveis sensíveis por município (CAMPOS_SENSIVEIS / Contexto.restrito)`  [INFERRED] [semantically similar]
  docs/analise/2026-11-analise-e-roadmap.md → CLAUDE.md
- `Logo do painel (web/img/logo.svg)` --semantically_similar_to--> `Logo Dashboard SINAN (SVG final, Inkscape 242x242)`  [INFERRED] [semantically similar]
  web/img/logo.svg → assets/logo.svg

## Import Cycles
- 3-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/tarefa.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/tarefa.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/meta.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/servicos.py -> sinan/api/__init__.py`

## Hyperedges (group relationships)
- **Aceite GPL do sistema base fecha P0 nº 2** — docs_plans_2026_12_11_aceite_gpl_sistema_base_excecao_gpl, docs_plans_2026_12_11_aceite_gpl_sistema_base_issue_26, docs_plans_2026_11_23_pendencias_priorizadas_p0_publicacao_vps, docs_plans_2026_11_17_containerizacao_pontos_validar_vps, regra_licencas_permissivas [EXTRACTED 1.00]
- **Contrato de variáveis do modo publicado** — docs_plans_2026_11_17_fase_0_publicacao_sinan_modo_publico, docs_plans_2026_11_17_fase_0_publicacao_sinan_hosts, docs_plans_2026_11_17_fase_0_publicacao_sinan_dados, sinan_config_publico, sinan_config_hosts_publicos, sinan_api_app_criar_app [EXTRACTED 1.00]
- **Correção D6: em aberto sem classificação** — docs_plans_2026_12_14_issue_30_canal_endemico_d6_divergencia, docs_plans_2026_12_14_issue_30_canal_endemico_em_aberto_60, docs_plans_2026_12_14_issue_30_canal_endemico_classificacao_disponivel, docs_plans_2026_12_14_issue_30_canal_endemico_anos_sem_coluna [EXTRACTED 1.00]
- **Shared analysis controls across screens (filters, measure toggle, export)** — docs_analise_capturas_visao_geral_celular_filter_bar, docs_analise_capturas_visao_geral_celular_measure_toggle, docs_analise_capturas_visao_geral_celular_export_button, docs_analise_capturas_visao_geral_celular_screen, docs_analise_capturas_variaveis_celular_screen [EXTRACTED 1.00]
- **Propostas para o gerente de UBS** — docs_analise_2026_11_comparacao_painel_ses_rr_indicadores_qualidade, docs_analise_2026_11_comparacao_painel_ses_rr_casos_em_aberto, docs_analise_2026_11_comparacao_painel_ses_rr_tela_esta_semana, docs_analise_2026_11_comparacao_painel_ses_rr_faixa_semanas_incompletas [EXTRACTED 1.00]
- **Decisões pendentes da Vigilância Epidemiológica local** — docs_analise_2026_12_validacao_canal_endemico_vigilancia_local, docs_analise_2026_12_agravos_e_ufs_principais_escolha_provisoria, docs_analise_2026_12_validacao_canal_endemico_decisoes_d1_d6, docs_analise_2026_11_analise_e_roadmap_n12_diagrama_controle, docs_analise_2026_11_analise_e_roadmap_n13_nivel_alerta [EXTRACTED 1.00]
- **Pilha de publicação na VPS com Docker** — docs_plans_2026_11_17_containerizacao_imagem_sinan_painel, docs_plans_2026_11_17_containerizacao_compose_servicos, docs_plans_2026_11_17_containerizacao_caddy_ratelimit, docs_plans_2026_11_17_containerizacao_painel_sh, docs_plans_2026_11_17_containerizacao_cron_no_host [EXTRACTED 1.00]
- **Telas de análise compartilham filtros e cartões de indicadores** — docs_analise_capturas_mapa_celular_barra_filtros, docs_analise_capturas_mapa_celular_cartoes_indicadores, docs_analise_capturas_mapa_celular_tela, docs_analise_capturas_perfil_celular_tela [EXTRACTED 1.00]
- **Métodos de canal endêmico comparados (painel, NT 01/2023, boletim SES-RR)** — docs_analise_2026_12_validacao_canal_endemico_canal_endemico, docs_analise_2026_12_validacao_canal_endemico_nt_01_2023, docs_analise_2026_12_validacao_canal_endemico_boletim_ses_rr, docs_analise_2026_12_validacao_canal_endemico_comparar_canal, docs_analise_2026_12_validacao_canal_endemico_anos_epidemicos [EXTRACTED 1.00]
- **Mesmas telas nos temas claro e escuro** — images_visao_geral_branco_image, images_visao_geral_preto_image, images_distribuicao_territorial_branco_image, images_distribuicao_territorial_preto_image, images_visao_geral_branco_tema_claro_escuro [EXTRACTED 1.00]
- **Fluxo de ingestão do SRAG** — docs_plans_2026_11_23_srag_sivep_gripe_opendatasus, sinan_srag, sinan_processar_derivar, docs_plans_2026_11_23_srag_sivep_gripe_listagem_ftp_json, tests_fixtures_srag_pagina [INFERRED 0.85]
- **Layout comum das telas (menu, filtros, aviso, cartoes)** — images_visao_geral_branco_menu_lateral, images_visao_geral_branco_barra_filtros, images_visao_geral_branco_aviso_dados_preliminares, images_visao_geral_branco_cartoes_indicadores [INFERRED 0.85]
- **Versoes do logo Dashboard SINAN** — assets_logo_jpeg, assets_logo_rascunho, assets_logo, web_img_logo [INFERRED 0.85]
- **Proteção de dados no modo publicado** — claude_modo_publicado, claude_campos_sensiveis, docs_analise_2026_11_analise_e_roadmap_privacidade_lgpd, docs_analise_2026_11_analise_e_roadmap_publicacao_duas_etapas, docs_analise_2026_11_analise_e_roadmap_supressao_contagens_pequenas [INFERRED 0.85]
- **SES-RR Power BI reference panels (arboviroses, malária, SINAN)** — docs_analise_capturas_ses_rr_arboviroses_image, docs_analise_capturas_ses_rr_malaria_image, docs_analise_capturas_ses_rr_sinan_image [INFERRED 0.85]
- **Subagentes do projeto (scout, builder, reviewer)** — _claude_agents_scout, _claude_agents_builder, _claude_agents_reviewer [INFERRED 0.95]

## Communities (80 total, 12 thin omitted)

### Community 0 - "Componentes da interface"
Cohesion: 0.05
Nodes (117): htmlAlertas(), ligarAlertas(), barrasHtml(), erroHtml(), esqueleto(), vazioHtml(), copiarLink(), htmlCabecalho() (+109 more)

### Community 1 - "Inicializador e catálogo de agravos"
Cohesion: 0.06
Nodes (63): abrir_quando_pronto(), main(), porta_livre(), Abre o dashboard no navegador (funciona sem internet)., Agravo, nome(), obter(), Catálogo dos agravos disponíveis no FTP do SINAN. Para cada código de arquivo… (+55 more)

### Community 2 - "Testes do painel.sh"
Cohesion: 0.07
Nodes (44): _em_ordem(), _linha(), Projeto, CompletedProcess, fixture, Path, scripts/painel.sh com um docker e um git falsos (anotam as chamadas num…, _saida() (+36 more)

### Community 3 - "Indicadores do topo"
Cohesion: 0.10
Nodes (48): contagem(), incidencia_disponivel(), indicadores(), Números do topo das telas: notificações, casos, incidência, letalidade..., A população do denominador é a total do município, por residência: não vale com…, A suavização também precisa da população de toda a área: não vale com município…, Todos os municípios da área (inclusive os sem casos), com casos e incidência., suavizada_disponivel() (+40 more)

### Community 4 - "Canal endêmico e alerta"
Cohesion: 0.10
Nodes (43): Series, alerta_municipios(), anos_epi_cobertos(), faixa_esperada(), nivel_alerta(), date, Quartis (lineares) dos casos por semana nos anos usados de cada série; semana…, Semana epidemiológica (domingo a sábado) que contém ``data`` menos 7 dias: já… (+35 more)

### Community 6 - "Filtros e cache da API"
Cohesion: 0.10
Nodes (26): FastAPI, Request, Cache dos resultados agregados, invalidado quando os dados mudam., anos(), area_base(), Contexto, lista(), Filtros do painel: lê os parâmetros da URL e monta o ``consultas.Filtro``. As… (+18 more)

### Community 7 - "Testes de implantação"
Cohesion: 0.11
Nodes (30): SEM_BASH_FLOCK, SEM_DOCKER, _alvos(), _bloco_caddy(), _caddyfile(), compose(), _compose_config(), _estagio_final() (+22 more)

### Community 8 - "Testes da API"
Cohesion: 0.07
Nodes (6): API do dashboard e proteção do servidor local (sinan/api/)., test_canal_com_faixa_nao_tem_motivo_e_marca_ano_coberto(), test_canal_motivo_poucos_anos_validos(), test_canal_motivo_sem_cobertura(), test_canal_usa_os_7_anos_cobertos_mais_recentes(), _visao_canal()

### Community 9 - "Descompressor DBC"
Cohesion: 0.10
Nodes (29): njit, _blast(), _construir(), dbc_para_dbf(), ndarray, Path, Descompressão de arquivos .DBC do DATASUS para .DBF. Formato do .DBC: o…, Descomprime ``entrada[pos_in:]`` em ``saida[pos_out:]``. Devolve a posição… (+21 more)

### Community 10 - "Montagem do app FastAPI"
Cohesion: 0.09
Nodes (26): RequestValidationError, Response, ArquivosInterface, criar_app(), _mensagem_validacao(), Monta a aplicação: rotas da API, erros, arquivos da interface e proteção local., Arquivos da pasta web/ sempre conferidos com o servidor ("no-cache"). A…, Erros de validação do FastAPI em português e numa linha só. (+18 more)

### Community 11 - "Testes da tela Exige atenção"
Cohesion: 0.19
Nodes (29): _canal(), _item(), _pedir(), Tela "Exige atenção esta semana": ``servicos.atencao`` e a rota…, Agravos sem dado real. Cada um: data, cobertos, disp, canal ((q1, q3), motivo…, simular(), test_atencao_arquivo_vazio_de_agravo_todos_casos(), test_atencao_cache_separa_os_recortes() (+21 more)

### Community 12 - "Conexão e classificação DuckDB"
Cohesion: 0.12
Nodes (29): DuckDBPyConnection, classificacao_disponivel(), conexao(), _conexao_base(), em_aberto_60(), _fora_sem_classificacao(), Condição que tira os anos cujo arquivo não tem a coluna CLASSI_FIN ("1=1" se…, ``None`` sem fichas nos anos; ``False`` se o agravo não tem classificação… (+21 more)

### Community 13 - "Testes do modo publicado"
Cohesion: 0.07
Nodes (4): parametrize, Modo publicado (SINAN_MODO=publico): domínio configurável e só leitura., test_publico_consultas_agregadas_funcionam(), test_publico_sem_fichas()

### Community 14 - "Tela Atualizar dados (capturas)"
Cohesion: 0.10
Nodes (26): Captura Atualizar dados (celular), Explicação em 3 passos (internet, filtra, offline), Seletor de download (UFs, anos, agravos), Tela Atualizar dados, Captura Atualizar dados (tema claro), Captura Atualizar dados (tema escuro), Botões de exportação (Excel, CSV), Captura Dados e exportação (celular) (+18 more)

### Community 15 - "Fixtures de teste"
Cohesion: 0.13
Nodes (23): MonkeyPatch, amostra_srag(), cliente(), cliente_local_com_srag(), dados_com_srag(), dados_srag(), dados_teste(), escrever_amostra_srag() (+15 more)

### Community 16 - "Telas SES-RR (capturas)"
Cohesion: 0.16
Nodes (24): SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards), SES-RR Malaria Monitoring Panel (Power BI: KPI tiles, sociodemographics, epi-week bars, timeline, municipality map + table), SES-RR SINAN Notifications Panel (Power BI: epi-week bars, sex donut, age pyramid, coded classification bars), Sobre os dados screenshot (mobile), Light and dark theme variants, Responsive mobile layout (stacked filters, hamburger menu), Sobre os dados screen, Sidebar navigation (Análise / Gestão) with Claro/Escuro theme switch (+16 more)

### Community 17 - "Rotas da API (pacote)"
Cohesion: 0.11
Nodes (19): Servidor local do dashboard: entrega a interface (pasta web/) e uma API JSON.…, Tela "Exige atenção esta semana"., Rotas da API, um arquivo por assunto. Cada um expõe um ``router`` (APIRouter)., api_variaveis(), api_variavel(), Filtros, ge, get (+11 more)

### Community 18 - "Rota Exige atenção"
Cohesion: 0.10
Nodes (23): api_atencao(), Filtros, get, atencao(), atencao_item(), canal_endemico(), filtro_da_serie(), _item_sem_nivel() (+15 more)

### Community 19 - "Script painel.sh"
Cohesion: 0.23
Nodes (20): ajuda(), avisar_endereco(), cmd_atualizar_dados(), cmd_conferir(), cmd_implantar(), cmd_logs(), cmd_status(), conferir_dominio() (+12 more)

### Community 20 - "SRAG (OpenDataSUS)"
Cohesion: 0.12
Nodes (20): Array, ChunkedArray, Plano: SRAG (SIVEP-Gripe) no modo local, Imports sem ciclo: srag não importa download, OpenDataSUS (dataset srag-2019-a-2026), SIVEP-Gripe (SRAG), ParquetFile, _data() (+12 more)

### Community 21 - "Rotas de dados e download"
Cohesion: 0.17
Nodes (16): BaseModel, field_validator, post, api_atualizar(), api_dados(), api_listar_ftp(), api_remover(), api_status() (+8 more)

### Community 22 - "Plano de containerização"
Cohesion: 0.14
Nodes (21): Serviço atualizar (perfil ferramentas, pull_policy never), Plano: containerização do painel publicado, compose.yaml: serviços painel, atualizar (perfil ferramentas) e proxy, Contrato entre as tarefas (imagem, usuário, /app, /dados, TZ America/Boa_Vista, porta 8501, healthcheck /api/meta), Atualização semanal pelo cron do host (segunda 3h), Trava contra execução dupla com flock no volume /dados/.atualizando, Imagem sinan-painel:atual (Dockerfile em dois estágios, usuário sinan UID 10001), Logs json-file com max-size 10m e max-file 3 (+13 more)

### Community 23 - "Rótulos e nomes amigáveis"
Cohesion: 0.15
Nodes (17): grupo(), _limpar(), nome_amigavel(), _periodo(), Nomes amigáveis e grupos para as variáveis da ficha (tela "Outras variáveis").…, Sufixo " (até 2010)" / " (após 2010)" quando o .def tem versões por período., Troca os códigos de "sem resposta" do DATASUS por um texto que qualquer pessoa…, valor_simples() (+9 more)

### Community 24 - "Baixar dados pelo terminal"
Cohesion: 0.16
Nodes (19): Aviso, _anos(), main(), Baixa e trata os dados do SINAN pelo terminal (precisa de internet). Sem…, OSError, limpar(), _executar(), iniciar() (+11 more)

### Community 25 - "Regras do CLAUDE.md"
Cohesion: 0.14
Nodes (20): Fluxo de commits e branches (feature/* a partir da develop, PR), Instruções do projeto (CLAUDE.md), Modo local (padrão, offline, .bat), Modo publicado (SINAN_MODO=publico), Ordenação com desempate em consultas paginadas, Política de licenças permissivas (sem GPL/AGPL; exceção ISSUE #26), Público: profissionais de saúde; texto em português simples, Regra: não citar assistente/IA no projeto (+12 more)

### Community 26 - "Qualidade da notificação"
Cohesion: 0.16
Nodes (18): anos_sem_coluna(), colunas(), _data_sql(), qualidade(), Expressão SQL que vira DATE ou NULL (coluna de texto ``DT_*``; só nomes de…, Anos cujo arquivo Parquet não tem a coluna (lê só o esquema)., Notificações dentro do prazo, entre as fichas com as duas datas válidas (ver…, dados_qualidade() (+10 more)

### Community 27 - "Agravos e UFs do site"
Cohesion: 0.15
Nodes (17): N12 — Diagrama de controle na curva semanal, N13 Nível de alerta por município, Agravos e UFs do site publicado (#31), Escolha provisória: dengue, chikungunya e zika de Roraima, 9 anos guardados, Febre do Oropouche ausente do FTP (#55), Tamanho do download por agravo e ano (arquivos nacionais do DATASUS), Validação do canal endêmico (#30), Exclusão de anos epidêmicos (>1,5× mediana, CANAL_EPIDEMICO) (+9 more)

### Community 28 - "Tela Distribuição territorial"
Cohesion: 0.20
Nodes (17): Distribuicao territorial (tema claro) screenshot, Mapa do municipio (Incidencia / Casos confirmados), Painel lateral do municipio com botao Ver perfil dos casos, Tabela Municipios selecionados (busca e exportacao), Tela Distribuicao territorial (Mapa e municipios), Distribuicao territorial (tema escuro) screenshot, Aviso de dados preliminares do ano corrente, Barra de filtros (Agravo, Periodo, Municipio, Contar por, Mais filtros) (+9 more)

### Community 29 - "Listagem FTP e testes SRAG"
Cohesion: 0.21
Nodes (14): listar_ftp(), Lista os arquivos do SINAN (FTP) e do SRAG (OpenDataSUS) e salva a listagem…, _disco_em_uso(), _falha(), SRAG do SIVEP-Gripe (sinan/srag.py): conversão para o formato do painel., _salvar_listagem(), test_atualizar_nao_usa_lista_antiga_quando_o_disco_falha(), test_erro_ao_gravar_a_listagem_tambem_e_erro_de_disco() (+6 more)

### Community 30 - "Rotas exportar e registros"
Cohesion: 0.17
Nodes (16): api_exportar(), api_registros(), _csv(), DataFrame, Filtros, ge, get, Query (+8 more)

### Community 31 - "Testes das faixas do mapa"
Cohesion: 0.26
Nodes (14): f(), js(), mod(), fixture, Faixas de cor do mapa (web/js/nucleo/faixas.js), rodadas com o node. O módulo é…, test_classe(), test_classe_acima_da_ultima_faixa_fica_na_ultima(), test_decimais_da_incidencia() (+6 more)

### Community 32 - "Histórico do canal endêmico"
Cohesion: 0.25
Nodes (15): anos_do_canal(), Anos do histórico de cada série, marcando os epidêmicos; só séries com anos…, _t(), test_agravo_raro_mediana_zero_nao_exclui(), test_ano_coberto_sem_registro_vale_zero(), test_cada_municipio_usa_a_sua_cobertura(), test_dois_anos_atipicos(), test_exclui_ano_epidemico() (+7 more)

### Community 33 - "Proteção local (ASGI)"
Cohesion: 0.16
Nodes (10): ASGIApp, SINAN_HOSTS (domínios aceitos), Receive, Scope, Send, ProtecaoLocal, Middleware ASGI que recusa pedidos que não vieram do próprio dashboard. -…, hosts_publicos() (+2 more)

### Community 34 - "Testes do link com filtros"
Cohesion: 0.24
Nodes (12): js(), mod(), fixture, Link com os filtros (web/js/nucleo/link.js), rodado com o node. O módulo é…, test_ida_e_volta(), test_link_substitui_o_recorte_inteiro(), test_sem_query(), test_todas_escolhida_vai_no_link() (+4 more)

### Community 35 - "Benchmark e InfoDengue"
Cohesion: 0.15
Nodes (13): Benchmark: TabNet, InfoDengue, Painel Arboviroses MS, Metabase, Power BI, InfoDengue (Fiocruz/FGV), N14 descartada; link para o InfoDengue do município, N14 Estimativa das últimas semanas (descartada), TabNet / TabWin (DATASUS), Painel SES-RR × nosso painel (gerentes de UBS), Atraso dos dados do FTP DATASUS, Casos em aberto há mais de 60 dias (+5 more)

### Community 36 - "Pendências priorizadas"
Cohesion: 0.18
Nodes (13): N17 Link com os filtros, Proxy Caddy com HTTPS automático e módulo caddy-ratelimit, Plano: pendências dos planos por prioridade, Ideias da comparação com o painel SES-RR, Fase 1 (N16 mapa com faixas, N17, N11 variação, N22 imagem/impressão, N15 primeira tela, link InfoDengue), Lista de pendências P0–P5 (seção 7.6 do roadmap), P0 1a: proxy da UFRR na frente da VPS (limite de pedidos vê um IP só), Supressão de contagens menores que 5 (+5 more)

### Community 37 - "Testes comparar canal"
Cohesion: 0.33
Nodes (12): DataFrame, Faixa com os parâmetros do Ministério (scripts/comparar_canal.py), com números…, {ano: {semana: casos}} -> ano_epi, sem_epi, casos., _semana(), _serie(), test_incidencia(), test_incidencia_sem_populacao_de_um_ano_avisa(), test_janela_de_cinco_semanas() (+4 more)

### Community 38 - "Testes consultar DNS"
Cohesion: 0.19
Nodes (9): fixture, scripts/consultar_dns.py: pergunta A/AAAA direto ao servidor DNS, sem…, Resposta com a mesma pergunta e os registros pedidos, com o nome comprimido…, Servidor DNS de mentira em 127.0.0.1 que responde 200.1.2.3 para A e nada para…, _resposta(), servidor_dns(), test_dominio_inexistente_nao_tem_ips(), test_erro_do_servidor_e_falta_de_resposta() (+1 more)

### Community 39 - "Roadmap e modos"
Cohesion: 0.21
Nodes (12): Variáveis sensíveis por município (CAMPOS_SENSIVEIS / Contexto.restrito), Análise e roadmap (nov/2026), Cron semanal com baixar_dados.py, Medição com dengue de Roraima no modo publicado, Modo local (dois cliques, offline), Modo público só leitura (SINAN_MODO=publico), N02 Login e perfis de acesso, N03 Área aberta só com números agregados (+4 more)

### Community 40 - "Plano de roadmap e fichas"
Cohesion: 0.18
Nodes (12): Plano: análise e roadmap de features, Benchmark (TabNet/TabWin, InfoDengue, painel arboviroses MS, Metabase, Power BI), Dois modos de uso (local e publicado), Fichas N01..N22 de novas funcionalidades, Tabela de riscos de publicação por rota, Plano: Fase 0 publicação só de leitura, Contorno do mapa sem cópias por combinação (N04), Inventário gravado de forma segura (escrita atômica) (+4 more)

### Community 41 - "Referências IBGE/TabNet"
Cohesion: 0.26
Nodes (11): FTP, baixar(), baixar_json(), gerar_mapa(), gerar_municipios(), gerar_populacao(), gerar_tabnet(), Gera os arquivos da pasta ``referencia/`` (uso do desenvolvedor). Esses… (+3 more)

### Community 42 - "Rotas das telas de análise"
Cohesion: 0.26
Nodes (11): api_mapa(), api_perfil(), api_qualidade(), api_visao(), Filtros, get, Telas de análise: visão geral, mapa e perfil dos casos., data_dos_arquivos() (+3 more)

### Community 43 - "Listagem OpenDataSUS"
Cohesion: 0.18
Nodes (12): ler_listagem(), listar(), paginas(), date, Endereços da página do conjunto, do mais provável ao de reserva (o nome muda…, Arquivos Parquet por ano, lidos do JSON embutido na página do OpenDataSUS., Consulta o OpenDataSUS. A primeira página com arquivos vale; nenhuma ->…, test_ler_listagem_compara_datas_como_data() (+4 more)

### Community 44 - "Inventário de arquivos"
Cohesion: 0.24
Nodes (11): ler_inventario(), Copia a situação (preliminar/final) da listagem para os anos já baixados, sem…, registrar_inventario(), _salvar_inventario(), sincronizar_situacao(), No Windows a troca falha (PermissionError) se outra thread estiver lendo o…, O inventário é gravado num arquivo temporário e trocado de uma vez: quem ler no…, test_inventario_gravado_por_troca() (+3 more)

### Community 45 - "Testes do tema"
Cohesion: 0.31
Nodes (7): contraste(), _luz(), parametrize, Contraste das cores do tema (fórmula da WCAG), nos temas claro e escuro., test_contraste_do_texto(), test_contraste_dos_graficos(), test_formula_de_contraste()

### Community 46 - "Issue #30 canal endêmico"
Cohesion: 0.25
Nodes (9): Plano: Issue #30 — fechar o que falta do canal endêmico (D1–D6), cq.anos_sem_coluna (anos cujo arquivo não tem CLASSI_FIN), classificacao_disponivel (agravo tem classificação?), Raiz em processar.py: lote vazio também grava confirmado=True, D1: quartis lineares, até 7 anos, mínimo 5 válidos, D6: divergência em classificacao_disponivel e em_aberto_60 (lote todo Notificado), Indicador em_aberto_60 (fichas em aberto há mais de 60 dias), Issue #30: canal endêmico (+1 more)

### Community 47 - "Taxa suavizada"
Cohesion: 0.36
Nodes (8): Incidência por 100 mil hab./ano suavizada pelo método bayesiano empírico…, taxa_suavizada(), parametrize, test_puxa_municipio_pequeno_para_a_media(), test_sem_casos_na_area_da_zero(), test_sem_populacao_fica_vazio_e_nao_entra_na_media(), test_sem_populacao_valida(), test_variancia_pequena_vira_a_media()

### Community 48 - "Cobertura e processamento SRAG"
Cohesion: 0.25
Nodes (9): anos_notificacao_cobertos(), Anos de notificação do inventário que têm todas as ``ufs`` (ou ``BR``), em…, processar(), Path, Converte o Parquet nacional do SRAG no Parquet do painel. Devolve o número de…, test_cobertura_pelo_inventario(), test_cobertura_sem_ufs_exige_br(), parametrize (+1 more)

### Community 49 - "Download FTP"
Cohesion: 0.31
Nodes (8): _ano(), baixar_arquivo(), _conectar(), _listar_sinan(), Path, Download dos arquivos .dbc do FTP do DATASUS., Baixa um .dbc com retomada em caso de queda de conexão., Arquivos do SINAN no FTP. Se um ano existir em FINAIS e em PRELIM, vale o…

### Community 50 - "Testes de download"
Cohesion: 0.25
Nodes (4): Exception, Resposta falsa do urllib: entrega ``partes`` e depois levanta ``erro`` (se…, _Resposta, test_baixar_completo()

### Community 51 - "Consulta DNS"
Cohesion: 0.39
Nodes (7): consultar(), ips_da_resposta(), main(), pergunta(), _pular_nome(), Pergunta os IPs (A e AAAA) de um domínio direto a servidores DNS. Usado pelo…, IPs dos registros A/AAAA. Domínio inexistente devolve vazio; outro erro do…

### Community 52 - "Testes de rotas diversas"
Cohesion: 0.25
Nodes (8): parametrize, test_exportar(), test_mapa_sem_incidencia_quando_filtro_nao_combina(), test_mapa_sem_suavizada_quando_filtro_nao_combina(), test_paineis(), test_remover_valida_itens(), test_topo_sem_incidencia_na_contagem_por_notificacao(), test_validacao_em_portugues()

### Community 53 - "Fase 0 publicação"
Cohesion: 0.29
Nodes (7): Atualização semanal por cron (baixar_dados.py / atualizar_servidor.sh), Fase 0 revisada (pré-requisitos de publicação), N04 Limites de exportação e de pedidos, N05 Erros sem detalhes internos, N08 Textos para quem acessa pela internet, N09 Contraste e cores do mapa, Decisão 7.1: publicação em duas etapas, primeira sem login

### Community 54 - "Comparar canal com Ministério"
Cohesion: 0.43
Nodes (6): _colunas(), faixa_ministerio(), main(), DataFrame, Compara a faixa histórica (canal endêmico) do painel com a do Ministério, para…, Q1, mediana e Q3 por semana como na NT 01/2023: sem excluir anos, quartis do…

### Community 55 - "Pipeline de atualização"
Cohesion: 0.33
Nodes (6): arquivo_mudou(), precisa_atualizar(), Junta download e tratamento em uma única chamada, usada pelo dashboard e pelo…, O arquivo publicado mudou desde o que foi baixado? No SRAG vale só a data do…, Resultado, test_publicacao_conjunta_nao_manda_baixar_de_novo()

### Community 56 - "Testes atenção no publicado"
Cohesion: 0.33
Nodes (7): _dois_acima(), test_atencao_publico_com_municipio_sem_sensiveis(), test_atencao_publico_municipio_oculta_pendencias_sem_historico(), test_atencao_publico_oculta_contagens_municipais(), test_atencao_publico_ordem_nao_entrega_numeros(), test_atencao_publico_sem_srag(), usefixtures

### Community 57 - "Logo do painel"
Cohesion: 0.47
Nodes (6): Logo Dashboard SINAN (SVG final, Inkscape 242x242), Logo Dashboard SINAN (raster JPEG), Logo Dashboard SINAN (rascunho SVG 500x500), Cruz da saude (logo motif), Curva epidemica (logo motif), Logo do painel (web/img/logo.svg)

### Community 58 - "Serviços do compose"
Cohesion: 0.53
Nodes (5): Healthcheck via /api/meta, Logs json-file com tamanho limitado, Rede interna sem saída para a internet, Serviço painel (Uvicorn, rede interna), Serviço proxy (Caddy, portas 80/443)

### Community 59 - "Data de referência"
Cohesion: 0.40
Nodes (6): data_referencia(), A mais antiga entre a data dos arquivos e a última notificação (a que existir)., date, ultima_notificacao(), test_ultima_notificacao_e_data_referencia(), test_data_referencia_usa_a_ultima_notificacao()

### Community 60 - "Release v0.1.0-pilot"
Cohesion: 0.60
Nodes (5): Plano: release em rascunho v0.1.0-pilot, Notas da release em português simples para profissionais de saúde, Release em rascunho v0.1.0-pilot (pré-release, alvo SHA de origin/main), Versão 0.1.0 no pyproject.toml e uv.lock, SinanLizando (nome do painel)

### Community 61 - "Cache memo"
Cohesion: 0.40
Nodes (5): memo(), Data do inventário: muda sempre que um arquivo é baixado ou removido., Devolve o valor guardado para ``chave`` ou calcula e guarda (LRU)., _versao(), T

### Community 62 - "Testes do menu"
Cohesion: 0.40
Nodes (5): _paginas(), (id, seção) na ordem do menu, lidos de PAGINAS em nucleo/estado.js., test_atencao_e_a_primeira_da_analise(), test_menu_poe_variaveis_no_fim_como_avancado(), test_qualidade_no_menu_depois_do_perfil()

### Community 63 - "Fixtures do modo publicado"
Cohesion: 0.40
Nodes (5): cliente_publico(), cliente_publico_com_srag(), municipio(), fixture, Um município da amostra com casos.

### Community 64 - "Pasta de dados"
Cohesion: 0.50
Nodes (4): _pasta_dados(), Path, Pasta dos dados: ``SINAN_DADOS`` ou ``dados/`` dentro do projeto., test_pasta_de_dados_pelo_ambiente()

### Community 65 - "Testes atenção (JS)"
Cohesion: 0.50
Nodes (4): _atencao_js(), test_atencao_erro_de_pedido_antigo_nao_escreve(), test_atencao_nao_se_aplica_so_com_calculo(), test_atencao_total_do_item_nao_depende_de_contagens_ocultas()

### Community 66 - "Testes de imports"
Cohesion: 0.50
Nodes (4): _exportados(), parametrize, Path, test_imports_existem()

### Community 67 - "Subagentes do projeto"
Cohesion: 1.00
Nodes (3): Subagente builder (implementação), Subagente reviewer (revisão), CLAUDE.md (regras do projeto)

### Community 68 - "Testes do alerta no mapa"
Cohesion: 0.67
Nodes (3): _alerta_falso(), test_mapa_traz_alerta(), test_mapa_publico_nao_mostra_contagem_semanal()

## Ambiguous Edges - Review These
- `Measure toggle (Confirmados / Prováveis / Notificações)` → `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)`  [AMBIGUOUS]
  docs/analise/capturas/ses-rr-arboviroses.png · relation: conceptually_related_to
- `Painel lateral do municipio com botao Ver perfil dos casos` → `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)`  [AMBIGUOUS]
  images/distribuicao territorial branco.png · relation: conceptually_related_to

## Knowledge Gaps
- **76 isolated node(s):** `TabNet / TabWin (DATASUS)`, `N04 Limites de exportação e de pedidos`, `N05 Erros sem detalhes internos`, `N08 Textos para quem acessa pela internet`, `N09 Contraste e cores do mapa` (+71 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `Measure toggle (Confirmados / Prováveis / Notificações)` and `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Painel lateral do municipio com botao Ver perfil dos casos` and `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `Análise e roadmap (nov/2026)` connect `Roadmap e modos` to `Benchmark e InfoDengue`, `Pendências priorizadas`, `Plano de roadmap e fichas`, `Issue #30 canal endêmico`, `SRAG (OpenDataSUS)`, `Plano de containerização`, `Regras do CLAUDE.md`, `Agravos e UFs do site`?**
  _High betweenness centrality (0.118) - this node is a cross-community bridge._
- **Why does `Plano: Issue #30 — fechar o que falta do canal endêmico (D1–D6)` connect `Issue #30 canal endêmico` to `Rotas da API (pacote)`, `Roadmap e modos`?**
  _High betweenness centrality (0.079) - this node is a cross-community bridge._
- **Why does `Plano: SRAG (SIVEP-Gripe) no modo local` connect `SRAG (OpenDataSUS)` to `Plano de roadmap e fichas`, `Pendências priorizadas`, `Roadmap e modos`?**
  _High betweenness centrality (0.041) - this node is a cross-community bridge._
- **What connects `TabNet / TabWin (DATASUS)`, `N04 Limites de exportação e de pedidos`, `N05 Erros sem detalhes internos` to the rest of the system?**
  _76 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Componentes da interface` be split into smaller, more focused modules?**
  _Cohesion score 0.05078743826297642 - nodes in this community are weakly interconnected._