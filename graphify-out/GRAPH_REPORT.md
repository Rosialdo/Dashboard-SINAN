# Graph Report - Dashboard-SINAN  (2026-12-22)

## Corpus Check
- 76 files · ~536,486 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 1938 nodes · 4547 edges · 97 communities (89 shown, 8 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 157 edges (avg confidence: 0.87)
- Token cost: 336,814 input · 0 output

## Community Hubs (Navigation)
- Testes da interface
- Serviços e montagem da API
- Testes da tela Exige atenção
- Fixtures de teste e variação
- Testes do painel.sh
- README, painel.sh e referências
- Processamento dos dados (Parquet)
- Testes da API
- Rótulos do TabNet
- Mapa e indicadores do topo
- Testes do modo publicado
- Testes de implantação
- Listagem FTP e testes SRAG
- Consultas DuckDB
- Roadmap e pendências por prioridade
- Baixar e atualizar dados
- Telas de dados e utilitários
- Rotas de dados e inventário
- Estado e lógica dos filtros
- Testes da primeira tela
- Descompressor DBC
- Roteador e cabeçalho
- Telas do painel e SES-RR (capturas)
- Barra de filtros e favoritos
- Testes das consultas
- SRAG (OpenDataSUS)
- Fases do roadmap
- Gráficos da visão geral e perfil
- Qualidade e filtro das consultas
- Testes de acessibilidade no navegador
- Tela Atualizar dados (capturas)
- Regras do CLAUDE.md
- Histórico do canal endêmico
- Plano de containerização
- Início da interface e impressão
- Dicas e acessibilidade (N10)
- Rotas exportar e registros
- Alerta por município
- Classificação e fichas em aberto
- Rota Exige atenção
- Testes dos favoritos
- Testes do link com filtros
- Tela Distribuição territorial
- Testes da variação (JS)
- Regionais de saúde e novos indicadores
- Testes do nome do arquivo
- Testes das faixas do mapa
- Testes do baixar (JS)
- Testes da tabela do gráfico
- Semanas encerradas e "Ver em tabela"
- Canal endêmico e cobertura
- Compose e teste de segurança
- Filtro por semanas e Issue #30
- Testes comparar canal
- Testes consultar DNS
- Tela Exige atenção e navegação
- Plano de roadmap e fichas
- Proteção local (ASGI)
- Benchmark e InfoDengue
- Rotas das telas e data dos arquivos
- Semana de referência do alerta
- Testes de rotas diversas
- Testes do estado da dica
- Testes do tema
- Taxa suavizada
- Testes da impressão
- Consulta DNS
- Testes do InfoDengue
- Fixtures do modo publicado
- Release v0.1.0-pilot
- Óbitos em investigação e última notificação
- Inicializador do painel
- Comparar canal com Ministério
- Testes da unidade da incidência
- Testes atenção no publicado
- Logo do painel
- Catálogo de agravos
- Testes de toque na pirâmide
- Testes de imports
- Testes do menu
- Qualidade por unidade e contagens pequenas
- Pasta de dados
- Testes atenção (JS)
- Erros de validação em português
- Conversão de tabelas para JSON
- Testes do alerta no mapa
- Fixture do servidor publicado
- Fixtures do navegador
- Testes da lista de municípios
- Fixture cache limpo
- Teste da data dos arquivos
- Tela Exige atenção (doc)
- Pacote dashboard-sinan
- Request (FastAPI)
- Series (pandas)
- CompletedProcess (testes)

## God Nodes (most connected - your core abstractions)
1. `Filtro` - 101 edges
2. `abrir()` - 49 edges
3. `Análise e roadmap (nov/2026)` - 38 edges
4. `alerta_municipios()` - 32 edges
5. `ico()` - 32 edges
6. `5.1 Matriz impacto × esforço` - 30 edges
7. `_linha()` - 29 edges
8. `simular()` - 28 edges
9. `_fonte()` - 27 edges
10. `_pedir()` - 24 edges

## Surprising Connections (you probably didn't know these)
- `Taxa suavizada para municípios pequenos (#57, PR #64)` --conceptually_related_to--> `taxa_suavizada()`  [INFERRED]
  docs/analise/2026-11-analise-e-roadmap.md → sinan/api/servicos.py
- `Cabeçalhos de segurança, HTTPS e erros sem detalhes` --conceptually_related_to--> `ProtecaoLocal`  [INFERRED]
  docs/seguranca/2026-12-17-teste-de-seguranca.md → sinan/api/seguranca.py
- `N12 — Diagrama de controle na curva semanal` --conceptually_related_to--> `canal_endemico()`  [INFERRED]
  docs/analise/2026-11-analise-e-roadmap.md → sinan/api/servicos.py
- `Indicadores de qualidade por prazo (#58, PR #63)` --conceptually_related_to--> `qualidade()`  [INFERRED]
  docs/analise/2026-11-analise-e-roadmap.md → sinan/consultas.py
- `Supressão de contagens menores que 5 (item 29, #53)` --semantically_similar_to--> `Variáveis sensíveis por município (CAMPOS_SENSIVEIS / Contexto.restrito)`  [INFERRED] [semantically similar]
  docs/analise/2026-11-analise-e-roadmap.md → CLAUDE.md

## Import Cycles
- 3-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/tarefa.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/tarefa.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/meta.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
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
- **Pilha de publicação na VPS com Docker** — docs_plans_2026_11_17_containerizacao_imagem_sinan_painel, docs_plans_2026_11_17_containerizacao_compose_servicos, docs_plans_2026_11_17_containerizacao_caddy_ratelimit, docs_plans_2026_11_17_containerizacao_painel_sh, docs_plans_2026_11_17_containerizacao_cron_no_host [EXTRACTED 1.00]
- **Telas de análise compartilham filtros e cartões de indicadores** — docs_analise_capturas_mapa_celular_barra_filtros, docs_analise_capturas_mapa_celular_cartoes_indicadores, docs_analise_capturas_mapa_celular_tela, docs_analise_capturas_perfil_celular_tela [EXTRACTED 1.00]
- **Métodos de canal endêmico comparados (painel, NT 01/2023, boletim SES-RR)** — docs_analise_2026_12_validacao_canal_endemico_canal_endemico, docs_analise_2026_12_validacao_canal_endemico_nt_01_2023, docs_analise_2026_12_validacao_canal_endemico_boletim_ses_rr, docs_analise_2026_12_validacao_canal_endemico_comparar_canal, docs_analise_2026_12_validacao_canal_endemico_anos_epidemicos [EXTRACTED 1.00]
- **Mesmas telas nos temas claro e escuro** — images_visao_geral_branco_image, images_visao_geral_preto_image, images_distribuicao_territorial_branco_image, images_distribuicao_territorial_preto_image, images_visao_geral_branco_tema_claro_escuro [EXTRACTED 1.00]
- **Uso do painel pelo teclado e leitor de tela** — docs_plans_2026_12_18_issue_39_teclado_leitor_de_tela_dicas_teclado, docs_plans_2026_12_18_issue_39_teclado_leitor_de_tela_tabela_ordenavel_teclado, docs_plans_2026_12_18_issue_39_teclado_leitor_de_tela_lista_ver_detalhes_municipio, docs_plans_2026_12_18_issue_39_teclado_leitor_de_tela_ver_em_tabela, docs_plans_2026_12_18_issue_39_teclado_leitor_de_tela_pular_para_conteudo, docs_plans_issue_42_botao_filtro_na_tabela [INFERRED 0.85]
- **Fluxo de ingestão do SRAG** — docs_plans_2026_11_23_srag_sivep_gripe_opendatasus, sinan_srag, sinan_processar_derivar, docs_plans_2026_11_23_srag_sivep_gripe_listagem_ftp_json, tests_fixtures_srag_pagina [INFERRED 0.85]
- **Layout comum das telas (menu, filtros, aviso, cartoes)** — images_visao_geral_branco_menu_lateral, images_visao_geral_branco_barra_filtros, images_visao_geral_branco_aviso_dados_preliminares, images_visao_geral_branco_cartoes_indicadores [INFERRED 0.85]
- **Versoes do logo Dashboard SINAN** — assets_logo_jpeg, assets_logo_rascunho, assets_logo, web_img_logo [INFERRED 0.85]
- **Proteção de privacidade no modo publicado** — claude_modo_publicado, claude_campos_sensiveis, docs_analise_2026_11_analise_e_roadmap_privacidade_lgpd, docs_analise_2026_11_analise_e_roadmap_modo_publico, docs_analise_2026_11_analise_e_roadmap_n20_filtro_semanas, docs_seguranca_2026_12_17_teste_de_seguranca_modo_publico_verificado [INFERRED 0.85]
- **Escolher, guardar e compartilhar um recorte** — docs_analise_2026_11_analise_e_roadmap_n17_link_filtros, docs_analise_2026_11_analise_e_roadmap_n18_regionais_saude, docs_analise_2026_11_analise_e_roadmap_n20_filtro_semanas, docs_analise_2026_11_analise_e_roadmap_n21_clique_filtra, docs_analise_2026_11_analise_e_roadmap_n24_favoritos, docs_analise_2026_11_analise_e_roadmap_n30_data_ano_limpar [INFERRED 0.85]
- **Regras que protegem contagens por município no site publicado** — docs_plans_issue_40_restrito_vale_para_regional, docs_plans_issue_41_semanas_nao_valem_publicado, docs_plans_issue_43_oculto_por_municipio, docs_plans_2026_12_16_imagem_impressao_grafico_oculto_sem_botao [INFERRED 0.85]
- **SES-RR Power BI reference panels (arboviroses, malária, SINAN)** — docs_analise_capturas_ses_rr_arboviroses_image, docs_analise_capturas_ses_rr_malaria_image, docs_analise_capturas_ses_rr_sinan_image [INFERRED 0.85]
- **Leitura epidemiológica pelo canal endêmico** — docs_analise_2026_11_analise_e_roadmap_n12_diagrama_controle, docs_analise_2026_11_analise_e_roadmap_n13_nivel_alerta, docs_analise_2026_11_analise_e_roadmap_exige_atencao, docs_analise_2026_11_analise_e_roadmap_validacao_vigilancia, readme_faixa_esperada_historico [INFERRED 0.95]
- **Mudanças que passam pela mesma barra e estado de filtros** — docs_plans_issue_40_filtro_regional, docs_plans_issue_41_filtro_semanas, docs_plans_issue_42_clique_filtra, docs_plans_issue_44_limpar_todos_filtros, docs_plans_issue_45_favoritos [INFERRED 0.95]
- **Primeira tela mais compacta (N15)** — docs_analise_capturas_primeira_tela_depois_celular_filtros_recolhidos, docs_analise_capturas_primeira_tela_depois_celular_indicadores_duas_colunas, docs_analise_capturas_primeira_tela_depois_notebook_filtros_compactos, docs_analise_capturas_primeira_tela_depois_notebook_indicadores_uma_linha, docs_analise_capturas_primeira_tela_depois_notebook_curva_primeira_tela [INFERRED 0.95]
- **Subagentes do projeto (scout, builder, reviewer)** — _claude_agents_scout, _claude_agents_builder, _claude_agents_reviewer [INFERRED 0.95]

## Communities (97 total, 8 thin omitted)

### Community 1 - "Serviços e montagem da API"
Cohesion: 0.06
Nodes (50): Público: profissionais de saúde; texto em português simples, N04 Limites de exportação e de pedidos, Melhorias de baixa severidade em andamento, FastAPI, Receita: nova rota (ROUTERS, ctx: Filtros) e nova tela (PAGINAS, MONTADORES), Response, ArquivosInterface, criar_app() (+42 more)

### Community 2 - "Testes da tela Exige atenção"
Cohesion: 0.07
Nodes (55): A tela converte a regional em lista de municípios (mun=a,b,c), le, Contexto, ge, Query, Request, Filtro da consulta + área usada no cálculo da população (UFs)., Site publicado com município escolhido: variáveis sensíveis não aparecem… (+47 more)

### Community 3 - "Fixtures de teste e variação"
Cohesion: 0.06
Nodes (55): Óbitos em investigação ocultos por município no site publicado, MonkeyPatch, fim_semana_epi(), Indicadores sem óbitos (nem os em investigação), letalidade e hospitalização., Último dia (sábado) da semana epidemiológica; a semana 1 é a que contém 4 de…, sem_sensiveis(), amostra_srag(), cliente() (+47 more)

### Community 4 - "Testes do painel.sh"
Cohesion: 0.07
Nodes (44): _em_ordem(), _linha(), Projeto, CompletedProcess, fixture, Path, scripts/painel.sh com um docker e um git falsos (anotam as chamadas num…, _saida() (+36 more)

### Community 5 - "README, painel.sh e referências"
Cohesion: 0.08
Nodes (46): Implantação na VPS do PRISM (11/12/2026), Atualização semanal pelo cron (segunda às 3h), painel.sh conferir (máquina pronta para a implantação), Cópias de segurança: guardar só o .env, README Dashboard SINAN, Favoritos (filtros salvos no navegador), Fontes de dados: FTP DATASUS SINAN, OpenDataSUS SRAG, TabNet, IBGE, Limite de pedidos por IP no proxy (Caddy) (+38 more)

### Community 6 - "Processamento dos dados (Parquet)"
Cohesion: 0.08
Nodes (45): Agravo, Conversor, cq.anos_sem_coluna (anos cujo arquivo não tem CLASSI_FIN), classificacao_disponivel (agravo tem classificação?), Raiz em processar.py: lote vazio também grava confirmado=True, D6: divergência em classificacao_disponivel e em_aberto_60 (lote todo Notificado), Indicador em_aberto_60 (fichas em aberto há mais de 60 dias), caminho_parquet() (+37 more)

### Community 7 - "Testes da API"
Cohesion: 0.05
Nodes (9): _filtro(), API do dashboard e proteção do servidor local (sinan/api/)., test_canal_com_faixa_nao_tem_motivo_e_marca_ano_coberto(), test_canal_com_semanas_usa_o_ano_inteiro(), test_canal_motivo_poucos_anos_validos(), test_canal_motivo_sem_cobertura(), test_canal_usa_os_7_anos_cobertos_mais_recentes(), test_semanas_do_filtro() (+1 more)

### Community 8 - "Rótulos do TabNet"
Cohesion: 0.08
Nodes (38): Dados salvos com rótulos oficiais do DATASUS; textos amigáveis só na exibição, N29 Dicionário de dados (fora do horizonte), Regra do óbito em investigação aplicada na consulta sobre evolucao_caso, grupo(), _limpar(), nome_amigavel(), _periodo(), Nomes amigáveis e grupos para as variáveis da ficha (tela "Outras variáveis").… (+30 more)

### Community 9 - "Mapa e indicadores do topo"
Cohesion: 0.12
Nodes (37): N10 Uso pelo teclado e leitor de tela, Lista única "Ver detalhes do município" no mapa, esqueletoKpis(), htmlKpis(), mostrarKpis(), PRIVADO, classe(), faixas() (+29 more)

### Community 10 - "Testes do modo publicado"
Cohesion: 0.05
Nodes (5): parametrize, Modo publicado (SINAN_MODO=publico): domínio configurável e só leitura., test_publico_consultas_agregadas_funcionam(), test_publico_sem_fichas(), test_publico_so_aceita_origem_https_do_dominio()

### Community 11 - "Testes de implantação"
Cohesion: 0.10
Nodes (35): CompletedProcess, SEM_BASH_FLOCK, SEM_DOCKER, _alvos(), _bloco_caddy(), _cabecalho_caddy(), _caddyfile(), compose() (+27 more)

### Community 12 - "Listagem FTP e testes SRAG"
Cohesion: 0.08
Nodes (32): Exception, listar_ftp(), Lista os arquivos do SINAN (FTP) e do SRAG (OpenDataSUS) e salva a listagem…, ler_listagem(), listar(), paginas(), date, Endereços da página do conjunto, do mais provável ao de reserva (o nome muda… (+24 more)

### Community 13 - "Consultas DuckDB"
Cohesion: 0.13
Nodes (38): AgravoInvalido, agravos_disponiveis(), anos(), _arquivos(), contagem(), _fonte(), municipios_da_uf(), piramide() (+30 more)

### Community 14 - "Roadmap e pendências por prioridade"
Cohesion: 0.09
Nodes (38): Análise e roadmap (nov/2026), Comitê de Ética (Resolução CNS 510/2016, CEP da UFRR), Atualização semanal por cron (baixar_dados.py / atualizar_servidor.sh), 1. Estado atual (stack, rotas, telas, F01-F26), Tela "Exige atenção esta semana" (#56, PR #69), Fase 3 (falta a N19), P5: ideias da comparação com a SES-RR, Marco Civil e guarda de logs (+30 more)

### Community 15 - "Baixar e atualizar dados"
Cohesion: 0.09
Nodes (33): Aviso, _anos(), main(), Baixa e trata os dados do SINAN pelo terminal (precisa de internet). Sem…, FTP, OSError, limpar(), estado() (+25 more)

### Community 16 - "Telas de dados e utilitários"
Cohesion: 0.17
Nodes (28): Telas do painel (Evolução, Mapa, Perfil, Exige atenção, Qualidade, Dados, Outras variáveis), barrasHtml(), erroHtml(), esqueleto(), vazioHtml(), kpi(), api(), baixar() (+20 more)

### Community 17 - "Rotas de dados e inventário"
Cohesion: 0.09
Nodes (31): BaseModel, SINAN_HOSTS (domínios aceitos), field_validator, post, api_atualizar(), api_dados(), api_listar_ftp(), api_remover() (+23 more)

### Community 18 - "Estado e lógica dos filtros"
Cohesion: 0.12
Nodes (31): Regras epidemiológicas (semana, confirmação, óbito, incidência), Plano: N21 (ISSUE #42) — clicar no gráfico para filtrar, Aviso "Filtro aplicado" com Desfazer, Filtrar pelo teclado na tabela "Ver em tabela", Clique no gráfico ou no mapa aplica o filtro, Ouvinte do clique ligado uma vez por elemento (el._clique), Região #anuncio para leitor de tela, No celular, só o segundo toque na mesma barra filtra (+23 more)

### Community 19 - "Testes da primeira tela"
Cohesion: 0.09
Nodes (34): abrir_varios_anos(), area_do_grafico_visivel(), com_variacao_e_percentuais(), com_varios_anos(), painel_aberto(), parametrize, Primeira tela compacta (N15), no navegador de verdade: Playwright com o Chrome…, Imita dengue com dois anos baixados: variação anual, percentual de confirmados… (+26 more)

### Community 20 - "Descompressor DBC"
Cohesion: 0.09
Nodes (31): Política de licenças permissivas (sem GPL/AGPL; exceção ISSUE #26), Metabase, njit, _blast(), _construir(), dbc_para_dbf(), ndarray, Path (+23 more)

### Community 21 - "Roteador e cabeçalho"
Cohesion: 0.13
Nodes (29): N17 Link com os filtros, Filtro "Município ou regional", Link e filtro guardado com mun em lista e reg, htmlAlertas(), htmlClique(), ligarAlertas(), copiarLink(), htmlCabecalho() (+21 more)

### Community 22 - "Telas do painel e SES-RR (capturas)"
Cohesion: 0.11
Nodes (33): Captura Primeira tela antes da N15 (celular), Captura Primeira tela antes da N15 (notebook), Filtros recolhidos no celular (Mostrar filtros), Captura Primeira tela depois da N15 (celular), Indicadores em duas colunas no celular, Curva semanal visível na primeira tela, Barra de filtros compacta em uma linha, Captura Primeira tela depois da N15 (notebook) (+25 more)

### Community 23 - "Barra de filtros e favoritos"
Cohesion: 0.15
Nodes (29): Recorte completo em texto (recorteTexto), abrir(), apagar(), avisar(), encaixarMenu(), htmlFavoritos(), htmlLista(), lerFavoritos() (+21 more)

### Community 24 - "Testes das consultas"
Cohesion: 0.10
Nodes (28): indicadores(), Todos os municípios da área (inclusive os sem casos), com casos e incidência., Números do topo das telas: notificações, casos, incidência, letalidade..., tabela_municipios(), populacao(), Soma da população dos anos selecionados (pessoas-ano) da área filtrada; 0 se…, validar_agravo(), _pop_si() (+20 more)

### Community 25 - "SRAG (OpenDataSUS)"
Cohesion: 0.09
Nodes (29): Array, ChunkedArray, Conferência pendente: SRAG 2019 a 2023 e Brasil inteiro, Plano: SRAG (SIVEP-Gripe) no modo local, Imports sem ciclo: srag não importa download, OpenDataSUS (dataset srag-2019-a-2026), SIVEP-Gripe (SRAG), ParquetFile (+21 more)

### Community 26 - "Fases do roadmap"
Cohesion: 0.15
Nodes (28): 2. Diagnóstico e lacunas (G01-G27), Fase 0 revisada (pré-requisitos de publicação), Fase 1 (entregue), Fase 2 (entregue), 5.1 Matriz impacto × esforço, N01 Endereço público configurável, N02 Login e perfis de acesso, N03 Área aberta só com números agregados (+20 more)

### Community 27 - "Gráficos da visão geral e perfil"
Cohesion: 0.18
Nodes (23): Plotly.toImage sobre cópia profunda da figura, Botão "Salvar imagem" nos gráficos (PNG), botaoImagem(), CFG, definirRedesenho(), dicaFiltro(), graficos, layoutBase() (+15 more)

### Community 28 - "Qualidade e filtro das consultas"
Cohesion: 0.11
Nodes (24): Complemento de "população" quando ela é a do grupo filtrado (" do mesmo…, Variação % do último ano do filtro sobre as mesmas semanas epidemiológicas de…, texto_grupo(), variacao_ano_anterior(), colunas(), _data_sql(), Filtro, qualidade() (+16 more)

### Community 29 - "Testes de acessibilidade no navegador"
Cohesion: 0.14
Nodes (27): _abrir_piramide(), _clicar_barra_com_casos(), Teclado e leitor de tela (N10, ISSUE #39), no navegador de verdade: Playwright…, Clica no meio da maior barra feminina da pirâmide (o Plotly recebe o clique…, test_ano_com_um_ano_so_no_periodo_nao_filtra(), test_botao_da_tabela_filtra_depois_de_trocar_o_tema(), test_clique_do_mouse_abaixo_da_dobra_traz_o_aviso_para_a_tela(), test_clique_do_mouse_e_anunciado_numa_regiao_viva_fixa() (+19 more)

### Community 30 - "Tela Atualizar dados (capturas)"
Cohesion: 0.10
Nodes (26): Captura Atualizar dados (celular), Explicação em 3 passos (internet, filtra, offline), Seletor de download (UFs, anos, agravos), Tela Atualizar dados, Captura Atualizar dados (tema claro), Captura Atualizar dados (tema escuro), Botões de exportação (Excel, CSV), Captura Dados e exportação (celular) (+18 more)

### Community 31 - "Regras do CLAUDE.md"
Cohesion: 0.10
Nodes (25): Subagente builder (implementação), Subagente reviewer (revisão), Subagente scout (busca), Cache só com resultados agregados, Variáveis sensíveis por município (CAMPOS_SENSIVEIS / Contexto.restrito), Fluxo de commits e branches (feature/* a partir da develop, PR), Instruções do projeto (CLAUDE.md), Interface em módulos JS nativos, sem build e sem CDN (+17 more)

### Community 32 - "Histórico do canal endêmico"
Cohesion: 0.18
Nodes (24): anos_do_canal(), faixa_esperada(), Anos do histórico de cada série, marcando os epidêmicos; só séries com anos…, Quartis (lineares) dos casos por semana nos anos usados de cada série; semana…, _t(), test_agravo_raro_mediana_zero_nao_exclui(), test_ano_coberto_sem_registro_vale_zero(), test_cada_municipio_usa_a_sua_cobertura() (+16 more)

### Community 33 - "Plano de containerização"
Cohesion: 0.11
Nodes (23): Serviço atualizar (perfil ferramentas, pull_policy never), Medição com dengue de Roraima no modo publicado, Modo público só leitura (SINAN_MODO=publico), Plano: containerização do painel publicado, Proxy Caddy com HTTPS automático e módulo caddy-ratelimit, compose.yaml: serviços painel, atualizar (perfil ferramentas) e proxy, Contrato entre as tarefas (imagem, usuário, /app, /dados, TZ America/Boa_Vista, porta 8501, healthcheck /api/meta), Atualização semanal pelo cron do host (segunda 3h) (+15 more)

### Community 34 - "Início da interface e impressão"
Cohesion: 0.18
Nodes (22): Plano: N22 — Imagem dos gráficos, impressão e aviso de andamento (ISSUE #36), Aviso "Preparando o arquivo..." na exportação, beforeprint síncrono: limite do menu do navegador, Ficha completa (csv_completo) com download direto, Folha web/css/impressao.css importada por último, Gráfico oculto por privacidade não mostra "Salvar imagem", Impressão e PDF limpos da tela (Imprimir, Ctrl+P), Largura dos gráficos calculada para o A4 (classe imprimindo) (+14 more)

### Community 35 - "Dicas e acessibilidade (N10)"
Cohesion: 0.22
Nodes (22): Plano: N10 (ISSUE #39) — teclado e leitor de tela, Dicas que abrem com foco, aceitam o mouse e fecham com Esc (1.4.13), Regras com decisão em funções puras sem import, testadas no node, Link "Pular para o conteúdo", Tabela de municípios ordenada pelo teclado (aria-sort), "Ver em tabela" em cada gráfico, WCAG 2.2 AA e WAI-ARIA APG, abrir() (+14 more)

### Community 36 - "Rotas exportar e registros"
Cohesion: 0.13
Nodes (23): api_exportar(), api_registros(), Filtros, ge, get, Query, Request, contagem() (+15 more)

### Community 37 - "Alerta por município"
Cohesion: 0.19
Nodes (20): alerta_municipios(), A semana está no intervalo de semanas do filtro (sem intervalo, qualquer uma)., (semana de referência, nível de cada município da área); ``alerta`` None quando…, semana_no_intervalo(), _alerta(), _hist(), _Mundo, Dados sintéticos no lugar das consultas: {cod6: uf}, casos por (cod6, ano_epi,… (+12 more)

### Community 38 - "Classificação e fichas em aberto"
Cohesion: 0.14
Nodes (21): anos_sem_coluna(), classificacao_disponivel(), em_aberto_60(), _fora_sem_classificacao(), Anos cujo arquivo Parquet não tem a coluna (lê só o esquema)., Condição que tira os anos cujo arquivo não tem a coluna CLASSI_FIN ("1=1" se…, ``None`` sem fichas nos anos; ``False`` se o agravo não tem classificação…, Fichas sem classificação final há mais de 60 dias na ``referencia`` (não lê… (+13 more)

### Community 39 - "Rota Exige atenção"
Cohesion: 0.11
Nodes (19): api_atencao(), Filtros, get, atencao(), atencao_item(), _item_sem_nivel(), janela_pendencias(), nivel_alerta() (+11 more)

### Community 40 - "Testes dos favoritos"
Cohesion: 0.24
Nodes (18): abrir_menu(), aviso(), escolher_sexo(), guardar_e_recarregar(), parametrize, Filtros favoritos (N24, ISSUE #45), no navegador de verdade: Playwright com o…, Põe ``valor`` direto no navegador (como um conteúdo antigo ou estragado) e abre…, salvar() (+10 more)

### Community 41 - "Testes do link com filtros"
Cohesion: 0.20
Nodes (16): js(), mod(), fixture, Link com os filtros (web/js/nucleo/link.js), rodado com o node. O módulo é…, test_ida_e_volta(), test_link_antigo_com_um_municipio(), test_link_substitui_o_recorte_inteiro(), test_lista_de_municipios() (+8 more)

### Community 42 - "Tela Distribuição territorial"
Cohesion: 0.20
Nodes (17): Distribuicao territorial (tema claro) screenshot, Mapa do municipio (Incidencia / Casos confirmados), Painel lateral do municipio com botao Ver perfil dos casos, Tabela Municipios selecionados (busca e exportacao), Tela Distribuicao territorial (Mapa e municipios), Distribuicao territorial (tema escuro) screenshot, Aviso de dados preliminares do ano corrente, Barra de filtros (Agravo, Periodo, Municipio, Contar por, Mais filtros) (+9 more)

### Community 43 - "Testes da variação (JS)"
Cohesion: 0.20
Nodes (15): js(), mod(), fixture, parametrize, Texto da variação em relação ao ano anterior (web/js/nucleo/variacao.js),…, test_arredonda_para_zero_e_igual(), test_arredondamento_simetrico(), test_aumento() (+7 more)

### Community 44 - "Regionais de saúde e novos indicadores"
Cohesion: 0.18
Nodes (16): Plano: N18 (ISSUE #40) — vários municípios e regionais de saúde, Base Territorial do DATASUS, referencia/regionais_saude.csv (município → regional), Soma por regional na tabela, no mapa e na exportação, Plano: N26 (ISSUE #43) — óbitos em investigação e incidência por sexo e idade, Incidência com filtro de sexo ou faixa etária, POPSVS: estimativas populacionais por município, idade e sexo (DATASUS/RIPSA), referencia/populacao_sexo_idade.csv.gz (2015 a 2026) (+8 more)

### Community 45 - "Testes do nome do arquivo"
Cohesion: 0.21
Nodes (14): js(), mod(), fixture, parametrize, Nomes de arquivo baixados e salvos pelo painel (web/js/nucleo/arquivo.js),…, test_nome_da_imagem(), test_nome_da_imagem_limita_tamanho(), test_nome_da_imagem_vazio() (+6 more)

### Community 46 - "Testes das faixas do mapa"
Cohesion: 0.26
Nodes (14): f(), js(), mod(), fixture, Faixas de cor do mapa (web/js/nucleo/faixas.js), rodadas com o node. O módulo é…, test_classe(), test_classe_acima_da_ultima_faixa_fica_na_ultima(), test_decimais_da_incidencia() (+6 more)

### Community 47 - "Testes do baixar (JS)"
Cohesion: 0.23
Nodes (14): pasta(), fixture, parametrize, Download com aviso de andamento (``baixar`` em web/js/nucleo/api.js), rodado…, rodar(), test_baixar_conexao_cai_durante_o_corpo(), test_baixar_depois_de_erro_libera_novo_pedido(), test_baixar_desabilita_todos_os_controles_durante() (+6 more)

### Community 48 - "Testes da tabela do gráfico"
Cohesion: 0.23
Nodes (13): js(), fixture, Tabela de dados de cada gráfico (web/js/nucleo/tabela-grafico.js), rodada com o…, test_categoria_repetida_vira_uma_linha(), test_curva_semanal_no_formato_de_visao_js(), test_horizontal_usa_customdata(), test_inicio_corta_as_semanas_antes_do_intervalo(), test_limites_dao_zero_ate_a_semana_encerrada_e_sem_dado_depois() (+5 more)

### Community 49 - "Semanas encerradas e "Ver em tabela""
Cohesion: 0.16
Nodes (13): Zero até a última semana encerrada, traço depois (limites), "Ver em tabela" começa na semana inicial (opção inicio), anos_epi_cobertos(), Anos epidemiológicos Y com Y e Y+1 baixados (parte dos casos de Y chega em…, Número da última semana epidemiológica de ``ano`` (52 ou 53)., {ano epidemiológico: última semana com contagem completa} na série semanal do…, semanas_do_ano(), semanas_encerradas() (+5 more)

### Community 50 - "Canal endêmico e cobertura"
Cohesion: 0.14
Nodes (14): canal_endemico(), filtro_da_serie(), UFs que a contagem da série cobre: as escolhidas, as dos municípios escolhidos…, Sem UF nem município, restringe à área cuja cobertura é conferida., (canal, motivo): faixa esperada por semana; sem ela, "sem_cobertura" (menos de…, ufs_da_serie(), anos_notificacao_cobertos(), Anos de notificação do inventário que têm todas as ``ufs`` (ou ``BR``), em… (+6 more)

### Community 51 - "Compose e teste de segurança"
Cohesion: 0.21
Nodes (12): Healthcheck via /api/meta, Logs json-file com tamanho limitado, Rede interna sem saída para a internet, Serviço painel (Uvicorn, rede interna), Serviço proxy (Caddy, portas 80/443), Teste de segurança do painel publicado (dez/2026), Arquivos que não podem ser servidos (.env, .git, dados) respondem 404, Método autorizado e não destrutivo (só leitura, sem força bruta) (+4 more)

### Community 52 - "Filtro por semanas e Issue #30"
Cohesion: 0.22
Nodes (12): Ideias da comparação com o painel SES-RR, Supressão de contagens menores que 5, Plano: Issue #30 — fechar o que falta do canal endêmico (D1–D6), D1: quartis lineares, até 7 anos, mínimo 5 válidos, Issue #30: canal endêmico, Documento de validação do canal endêmico para a vigilância, Plano: N20 (ISSUE #41) — filtro por semanas epidemiológicas, ano_epi = ano no WHERE do filtro de semanas (+4 more)

### Community 53 - "Testes comparar canal"
Cohesion: 0.33
Nodes (12): DataFrame, Faixa com os parâmetros do Ministério (scripts/comparar_canal.py), com números…, {ano: {semana: casos}} -> ano_epi, sem_epi, casos., _semana(), _serie(), test_incidencia(), test_incidencia_sem_populacao_de_um_ano_avisa(), test_janela_de_cinco_semanas() (+4 more)

### Community 54 - "Testes consultar DNS"
Cohesion: 0.19
Nodes (9): fixture, scripts/consultar_dns.py: pergunta A/AAAA direto ao servidor DNS, sem…, Resposta com a mesma pergunta e os registros pedidos, com o nome comprimido…, Servidor DNS de mentira em 127.0.0.1 que responde 200.1.2.3 para A e nada para…, _resposta(), servidor_dns(), test_dominio_inexistente_nao_tem_ips(), test_erro_do_servidor_e_falta_de_resposta() (+1 more)

### Community 55 - "Tela Exige atenção e navegação"
Cohesion: 0.26
Nodes (11): PAGINAS, irPara(), oculta(), paginaAtual(), acima(), bloco(), fx(), linha() (+3 more)

### Community 56 - "Plano de roadmap e fichas"
Cohesion: 0.18
Nodes (12): Plano: análise e roadmap de features, Benchmark (TabNet/TabWin, InfoDengue, painel arboviroses MS, Metabase, Power BI), Dois modos de uso (local e publicado), Fichas N01..N22 de novas funcionalidades, Tabela de riscos de publicação por rota, Plano: Fase 0 publicação só de leitura, Contorno do mapa sem cópias por combinação (N04), Inventário gravado de forma segura (escrita atômica) (+4 more)

### Community 57 - "Proteção local (ASGI)"
Cohesion: 0.24
Nodes (6): ASGIApp, Receive, Scope, Send, ProtecaoLocal, Middleware ASGI que recusa pedidos que não vieram do próprio dashboard. -…

### Community 58 - "Benchmark e InfoDengue"
Cohesion: 0.20
Nodes (11): Benchmark: TabNet, InfoDengue, Painel Arboviroses MS, Metabase, Power BI, InfoDengue (Fiocruz/FGV), N14 descartada; link para o InfoDengue do município, N14 Estimativa das últimas semanas (descartada), N19 Tabulação cruzada (pendente), Painel de Monitoramento das Arboviroses (Ministério da Saúde), Power BI, TabNet / TabWin (DATASUS) (+3 more)

### Community 59 - "Rotas das telas e data dos arquivos"
Cohesion: 0.25
Nodes (11): api_mapa(), api_perfil(), api_qualidade(), api_visao(), Filtros, get, data_do_arquivo(), data_dos_arquivos() (+3 more)

### Community 60 - "Semana de referência do alerta"
Cohesion: 0.20
Nodes (11): data_referencia(), date, A mais antiga entre a data dos arquivos e a última notificação (a que existir)., Semana epidemiológica (domingo a sábado) que contém ``data`` menos 7 dias: já…, Todos os anos de notificação em que caem fichas da semana estão baixados., semana_coberta(), semana_referencia(), parametrize (+3 more)

### Community 61 - "Testes de rotas diversas"
Cohesion: 0.18
Nodes (11): parametrize, test_exportar(), test_exportar_municipios_diz_a_unidade_da_incidencia(), test_mapa_sem_incidencia_quando_filtro_nao_combina(), test_mapa_sem_suavizada_quando_filtro_nao_combina(), test_nome_do_arquivo_exportado_diz_as_semanas(), test_paineis(), test_remover_valida_itens() (+3 more)

### Community 62 - "Testes do estado da dica"
Cohesion: 0.29
Nodes (9): js(), fixture, Estado da dica flutuante (web/js/nucleo/estado-dica.js), rodado com o node como…, test_esc_fecha_mesmo_com_foco_e_mouse(), test_foco_abre(), test_ids_preservados(), test_mouse_em_outro_alvo_vence(), test_mouse_fora_nao_fecha_a_do_foco() (+1 more)

### Community 63 - "Testes do tema"
Cohesion: 0.31
Nodes (7): contraste(), _luz(), parametrize, Contraste das cores do tema (fórmula da WCAG), nos temas claro e escuro., test_contraste_do_texto(), test_contraste_dos_graficos(), test_formula_de_contraste()

### Community 64 - "Taxa suavizada"
Cohesion: 0.36
Nodes (8): Incidência por 100 mil hab./ano suavizada pelo método bayesiano empírico…, taxa_suavizada(), parametrize, test_puxa_municipio_pequeno_para_a_media(), test_sem_casos_na_area_da_zero(), test_sem_populacao_fica_vazio_e_nao_entra_na_media(), test_sem_populacao_valida(), test_variancia_pequena_vira_a_media()

### Community 65 - "Testes da impressão"
Cohesion: 0.36
Nodes (8): pasta(), fixture, Preparação da impressão (web/js/componentes/impressao.js), rodada com o node.…, rodar(), test_clique_duplo_imprime_uma_vez_e_preparado(), test_falha_no_redesenho_volta_a_tela_como_estava(), test_imprimir_prepara_antes(), test_restaurar_volta_o_tema()

### Community 66 - "Consulta DNS"
Cohesion: 0.39
Nodes (7): consultar(), ips_da_resposta(), main(), pergunta(), _pular_nome(), Pergunta os IPs (A e AAAA) de um domínio direto a servidores DNS. Usado pelo…, IPs dos registros A/AAAA. Domínio inexistente devolve vazio; outro erro do…

### Community 67 - "Testes do InfoDengue"
Cohesion: 0.36
Nodes (6): js(), fixture, parametrize, Endereço do InfoDengue (web/js/nucleo/infodengue.js), rodado com o node como o…, test_arboviroses(), test_sem_link()

### Community 68 - "Fixtures do modo publicado"
Cohesion: 0.25
Nodes (8): cliente_publico(), cliente_publico_com_srag(), municipio(), municipios_da_regional(), publico_dengue(), fixture, Um município da amostra com casos., Os municípios da regional com mais municípios na amostra (vão juntos em…

### Community 69 - "Release v0.1.0-pilot"
Cohesion: 0.38
Nodes (7): Plano: release em rascunho v0.1.0-pilot, git archive aplica .gitattributes (*.bat eol=crlf) no zip, Notas da release em português simples para profissionais de saúde, Release em rascunho v0.1.0-pilot (pré-release, alvo SHA de origin/main), Versão 0.1.0 no pyproject.toml e uv.lock, SinanLizando (nome do painel), Sidebar com marca SinanLizando, #nav e seletor de tema

### Community 70 - "Óbitos em investigação e última notificação"
Cohesion: 0.29
Nodes (7): Óbitos em investigação, indicadores(), date, ultima_notificacao(), test_obitos_em_investigacao_entre_as_nao_descartadas(), test_obitos_em_investigacao_seguem_os_filtros(), test_ultima_notificacao_e_data_referencia()

### Community 71 - "Inicializador do painel"
Cohesion: 0.43
Nodes (6): abrir_quando_pronto(), main(), porta_livre(), Abre o dashboard no navegador (funciona sem internet)., migrar_arquivos(), Atualiza Parquets gravados pela versão 1.0 para os nomes de colunas atuais.

### Community 72 - "Comparar canal com Ministério"
Cohesion: 0.43
Nodes (6): _colunas(), faixa_ministerio(), main(), DataFrame, Compara a faixa histórica (canal endêmico) do painel com a do Ministério, para…, Q1, mediana e Q3 por semana como na NT 01/2023: sem excluir anos, quartis do…

### Community 73 - "Testes da unidade da incidência"
Cohesion: 0.38
Nodes (5): js(), fixture, Unidade da incidência (web/js/nucleo/incidencia.js), rodado com o node. O…, test_com_semanas_e_acumulada_nelas(), test_sem_semanas_continua_igual()

### Community 74 - "Testes atenção no publicado"
Cohesion: 0.33
Nodes (7): _dois_acima(), test_atencao_publico_com_municipio_sem_sensiveis(), test_atencao_publico_municipio_oculta_pendencias_sem_historico(), test_atencao_publico_oculta_contagens_municipais(), test_atencao_publico_ordem_nao_entrega_numeros(), test_atencao_publico_sem_srag(), usefixtures

### Community 75 - "Logo do painel"
Cohesion: 0.47
Nodes (6): Logo Dashboard SINAN (SVG final, Inkscape 242x242), Logo Dashboard SINAN (raster JPEG), Logo Dashboard SINAN (rascunho SVG 500x500), Cruz da saude (logo motif), Curva epidemica (logo motif), Logo do painel (web/img/logo.svg)

### Community 76 - "Catálogo de agravos"
Cohesion: 0.47
Nodes (5): Agravo, nome(), obter(), Catálogo dos agravos disponíveis no FTP do SINAN. Para cada código de arquivo…, test_meta_informa_a_fonte_de_cada_agravo()

### Community 77 - "Testes de toque na pirâmide"
Cohesion: 0.50
Nodes (5): _celular_na_piramide(), Contexto de tela de toque na pirâmide e o centro da maior barra feminina., test_no_toque_o_primeiro_toque_antigo_nao_vale_mais(), test_no_toque_o_primeiro_toque_mostra_o_valor_e_o_segundo_filtra(), _toque_so_mostra_o_valor()

### Community 78 - "Testes de imports"
Cohesion: 0.40
Nodes (5): _exportados(), parametrize, Path, test_imports_existem(), test_sem_codigo_embutido()

### Community 79 - "Testes do menu"
Cohesion: 0.40
Nodes (5): _paginas(), (id, seção) na ordem do menu, lidos de PAGINAS em nucleo/estado.js., test_atencao_e_a_primeira_da_analise(), test_menu_poe_variaveis_no_fim_como_avancado(), test_qualidade_no_menu_depois_do_perfil()

### Community 80 - "Qualidade por unidade e contagens pequenas"
Cohesion: 0.50
Nodes (4): Casos em aberto há mais de 60 dias, Indicadores de qualidade da notificação por unidade, Recorte por unidade notificadora (ID_UNIDADE), Supressão de contagens pequenas (< 5)

### Community 81 - "Pasta de dados"
Cohesion: 0.50
Nodes (4): _pasta_dados(), Path, Pasta dos dados: ``SINAN_DADOS`` ou ``dados/`` dentro do projeto., test_pasta_de_dados_pelo_ambiente()

### Community 82 - "Testes atenção (JS)"
Cohesion: 0.50
Nodes (4): _atencao_js(), test_atencao_erro_de_pedido_antigo_nao_escreve(), test_atencao_nao_se_aplica_so_com_calculo(), test_atencao_total_do_item_nao_depende_de_contagens_ocultas()

### Community 83 - "Erros de validação em português"
Cohesion: 0.67
Nodes (3): RequestValidationError, _mensagem_validacao(), Erros de validação do FastAPI em português e numa linha só.

### Community 84 - "Conversão de tabelas para JSON"
Cohesion: 0.67
Nodes (3): DataFrame, DataFrame -> lista de dicionários, com vazios como None., registros()

### Community 85 - "Testes do alerta no mapa"
Cohesion: 0.67
Nodes (3): _alerta_falso(), test_mapa_traz_alerta(), test_mapa_publico_nao_mostra_contagem_semanal()

### Community 86 - "Fixture do servidor publicado"
Cohesion: 0.67
Nodes (3): publicado(), fixture, Põe o servidor de teste, que roda neste mesmo processo, no modo publicado.

### Community 87 - "Fixtures do navegador"
Cohesion: 0.67
Nodes (3): endereco(), navegador(), fixture

### Community 88 - "Testes da lista de municípios"
Cohesion: 0.67
Nodes (3): escolher(), Escolhe ``valor`` na lista de município e espera a tela ser redesenhada., test_regional_e_varios_municipios()

## Ambiguous Edges - Review These
- `Measure toggle (Confirmados / Prováveis / Notificações)` → `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)`  [AMBIGUOUS]
  docs/analise/capturas/ses-rr-arboviroses.png · relation: conceptually_related_to
- `Painel lateral do municipio com botao Ver perfil dos casos` → `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)`  [AMBIGUOUS]
  images/distribuicao territorial branco.png · relation: conceptually_related_to

## Knowledge Gaps
- **66 isolated node(s):** `Subagente scout (busca)`, `SEM_INFO`, `COLUNAS`, `QUADROS`, `atualizar_servidor.sh script` (+61 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **8 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `Measure toggle (Confirmados / Prováveis / Notificações)` and `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Painel lateral do municipio com botao Ver perfil dos casos` and `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `Filtro` connect `Qualidade e filtro das consultas` to `Histórico do canal endêmico`, `Testes da tela Exige atenção`, `Fixtures de teste e variação`, `Rotas exportar e registros`, `Alerta por município`, `Classificação e fichas em aberto`, `Óbitos em investigação e última notificação`, `Comparar canal com Ministério`, `Consultas DuckDB`, `Semanas encerradas e "Ver em tabela"`, `Canal endêmico e cobertura`, `Filtro por semanas e Issue #30`, `Testes das consultas`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Why does `Análise e roadmap (nov/2026)` connect `Roadmap e pendências por prioridade` to `Plano de containerização`, `Início da interface e impressão`, `Fases do roadmap`, `Dicas e acessibilidade (N10)`, `Regionais de saúde e novos indicadores`, `Estado e lógica dos filtros`, `Filtro por semanas e Issue #30`, `Telas do painel e SES-RR (capturas)`, `Plano de roadmap e fichas`, `SRAG (OpenDataSUS)`, `Benchmark e InfoDengue`, `Regras do CLAUDE.md`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._
- **Why does `_bloco_caddy()` connect `Testes de implantação` to `Rotas de dados e inventário`?**
  _High betweenness centrality (0.038) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Análise e roadmap (nov/2026)` (e.g. with `Captura Primeira tela antes da N15 (celular)` and `Captura Primeira tela antes da N15 (notebook)`) actually correct?**
  _`Análise e roadmap (nov/2026)` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Subagente scout (busca)`, `SEM_INFO`, `COLUNAS` to the rest of the system?**
  _66 weakly-connected nodes found - possible documentation gaps or missing edges._