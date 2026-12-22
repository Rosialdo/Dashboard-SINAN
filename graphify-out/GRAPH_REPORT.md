# Graph Report - Dashboard-SINAN  (2026-12-22)

## Corpus Check
- 36 files · ~550,145 words
- Verdict: corpus is large enough that graph structure adds value.

## Summary
- 2189 nodes · 5184 edges · 115 communities (103 shown, 12 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 206 edges (avg confidence: 0.88)
- Token cost: 173,358 input · 0 output

## Community Hubs (Navigation)
- Testes da interface
- Recortes indígena e de fronteira
- Testes de navegador (semanas, unidade, tabulação)
- Telas do painel (JS)
- Fixtures de teste e variação
- Testes do painel.sh
- Testes da tela Exige atenção
- Rótulos do TabNet
- Mapa e indicadores do topo
- Testes da API
- Consultas DuckDB
- Testes de implantação
- Testes do modo publicado
- Processamento dos dados (Parquet)
- Testes da primeira tela
- Telas do painel e SES-RR (capturas)
- Serviços e montagem da API
- Classificação e fichas em aberto
- Plano de containerização
- Estado e lógica dos filtros
- Indicadores e comparação do canal
- Descompressor DBC
- Listagem FTP e testes SRAG
- Dicas e acessibilidade (N10)
- Fases do roadmap
- Rotas de dados e inventário
- Testes de acessibilidade no navegador
- Barra de filtros e favoritos
- Regionais, óbitos e incidência
- Canal endêmico e cobertura
- Qualidade e filtro das consultas
- Tela Atualizar dados (capturas)
- Baixar e atualizar dados
- Início da interface e impressão
- Filtros favoritos e link
- Tabulação cruzada
- Histórico do canal endêmico
- Testes da tabulação cruzada
- SRAG (OpenDataSUS)
- Gráficos da visão geral e perfil
- README, painel.sh e referências
- Testes da qualidade por unidade
- Roteador, ícones e alertas
- Respostas e segurança da API
- Alerta por município
- Regras do CLAUDE.md
- Testes dos favoritos
- Testes das consultas
- Testes do link com filtros
- Compose e teste de segurança
- Plano de roadmap e fichas
- Tela Distribuição territorial
- Testes da variação (JS)
- Filtro por semanas e Issue #30
- Qualidade por unidade notificadora
- Fixtures do modo publicado
- Testes do nome do arquivo
- Testes das faixas do mapa
- Ideias da comparação com a SES-RR
- Semanas incompletas e InfoDengue
- Registros e exportação
- Rotas de variáveis e filtros
- Testes do baixar (JS)
- Testes da tabela do gráfico
- Semanas encerradas e "Ver em tabela"
- Fase 0 e publicação
- Roadmap e pendências por prioridade
- Semana de referência do alerta
- Testes comparar canal
- Testes consultar DNS
- Proteção local (ASGI)
- README e implantação na VPS
- Download do SRAG
- Testes de rotas diversas
- Testes do estado da dica
- Taxa suavizada
- Regionais de saúde e novos indicadores
- Download pelo FTP do DATASUS
- Testes do tema
- Testes da impressão
- Rotas das telas e data dos arquivos
- Consulta DNS
- Testes do InfoDengue
- Release v0.1.0-pilot
- Inicializador do painel
- Processamento do SRAG
- Testes da unidade da incidência
- Testes atenção no publicado
- Logo do painel
- Cache de resultados agregados
- Catálogo de agravos
- Testes de toque na pirâmide
- Testes de imports
- Testes do menu
- Arquivos da interface
- Rota Exige atenção
- Testes do motivo do canal
- Testes atenção (JS)
- Erros de validação em português
- Pasta de dados
- Fixture do servidor publicado
- Fixtures do navegador
- Testes da lista de municípios
- Testes do alerta no mapa
- Fixture cache limpo
- Teste das semanas do filtro
- Teste da data dos arquivos
- Tela Exige atenção (doc)
- Pacote dashboard-sinan
- Request (FastAPI)
- Series (pandas)
- Tipo ge (validação)
- Rotas exportar e registros
- CompletedProcess (testes)

## God Nodes (most connected - your core abstractions)
1. `Filtro` - 115 edges
2. `abrir()` - 49 edges
3. `Análise e roadmap (nov/2026)` - 41 edges
4. `ico()` - 36 edges
5. `alerta_municipios()` - 32 edges
6. `_fonte()` - 31 edges
7. `abrir()` - 31 edges
8. `5.1 Matriz impacto × esforço` - 30 edges
9. `_linha()` - 29 edges
10. `simular()` - 25 edges

## Surprising Connections (you probably didn't know these)
- `Público: profissionais de saúde; texto em português simples` --references--> `ErroUsuario`  [INFERRED]
  CLAUDE.md → sinan/api/respostas.py
- `Cabeçalhos de segurança, HTTPS e erros sem detalhes` --conceptually_related_to--> `ProtecaoLocal`  [INFERRED]
  docs/seguranca/2026-12-17-teste-de-seguranca.md → sinan/api/seguranca.py
- `Supressão de contagens menores que 5 (item 29, #53)` --semantically_similar_to--> `Variáveis sensíveis por município (CAMPOS_SENSIVEIS / Contexto.restrito)`  [INFERRED] [semantically similar]
  docs/analise/2026-11-analise-e-roadmap.md → CLAUDE.md
- `Nomes dos países (paisnet.dbf do TabNet, em paisnet.cnv)` --conceptually_related_to--> `paises_cnv()`  [INFERRED]
  README.md → scripts/gerar_referencias.py
- `Taxa suavizada para municípios pequenos (#57, PR #64)` --conceptually_related_to--> `taxa_suavizada()`  [INFERRED]
  docs/analise/2026-11-analise-e-roadmap.md → sinan/api/servicos.py

## Import Cycles
- 3-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/tabulacao.py -> sinan/api/__init__.py`
- 3-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/tabulacao.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/tabulacao.py -> sinan/api/filtros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/dados.py -> sinan/api/tarefa.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/tabulacao.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/tabulacao.py -> sinan/api/rotas/registros.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/dados.py -> sinan/api/__init__.py`
- 4-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/variaveis.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/painel.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/registros.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/tabulacao.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/tabulacao.py -> sinan/api/rotas/registros.py -> sinan/api/servicos.py -> sinan/api/__init__.py`
- 5-file cycle: `sinan/api/__init__.py -> sinan/api/app.py -> sinan/api/rotas/__init__.py -> sinan/api/rotas/atencao.py -> sinan/api/filtros.py -> sinan/api/__init__.py`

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

## Communities (115 total, 12 thin omitted)

### Community 1 - "Recortes indígena e de fronteira"
Cohesion: 0.05
Nodes (64): Plano: ISSUE #51 — recortes indígena e de fronteira, só no modo local, Pacaraima e Bonfim indicadas por texto na tabela por município, Casos com provável infecção fora do Brasil, por país, Pessoas indígenas: casos, base e percentual, por município, Bloco de recortes na tela "Perfil dos casos" (chave recortes em /api/perfil), Sem taxa entre indígenas nem casos em migrantes, Recortes só no modo local: ausentes da resposta no publicado, Tabela de países paisnet.cnv, convertida do paisnet.dbf do TabNet (+56 more)

### Community 2 - "Testes de navegador (semanas, unidade, tabulação)"
Cohesion: 0.07
Nodes (57): codigos(), com_unidades(), parametrize, Tabela por unidade notificadora na tela "Qualidade dos dados" (ISSUE #50), no…, Redesenha a tela com uma resposta inventada do servidor., test_amostra_real_soma_fecha_e_em_aberto_nao_se_aplica(), test_avisa_quando_a_unidade_nao_aparece_inteira(), test_exportar_baixa_a_planilha() (+49 more)

### Community 3 - "Telas do painel (JS)"
Cohesion: 0.11
Nodes (45): N19 Tabulação cruzada (entregue, só no modo local), Qualidade por unidade notificadora (código CNES), no painel instalado, Tabulação cruzada: duas variáveis à escolha, com totais e CSV (só no modo local), Telas do painel (Evolução, Mapa, Perfil, Exige atenção, Qualidade, Tabulação cruzada, Dados, Outras variáveis), barrasHtml(), erroHtml(), esqueleto(), vazioHtml() (+37 more)

### Community 4 - "Fixtures de teste e variação"
Cohesion: 0.06
Nodes (55): Óbitos em investigação ocultos por município no site publicado, MonkeyPatch, fim_semana_epi(), Indicadores sem óbitos (nem os em investigação), letalidade e hospitalização., Último dia (sábado) da semana epidemiológica; a semana 1 é a que contém 4 de…, sem_sensiveis(), amostra_srag(), cliente() (+47 more)

### Community 5 - "Testes do painel.sh"
Cohesion: 0.07
Nodes (44): _em_ordem(), _linha(), Projeto, CompletedProcess, fixture, Path, scripts/painel.sh com um docker e um git falsos (anotam as chamadas num…, _saida() (+36 more)

### Community 6 - "Testes da tela Exige atenção"
Cohesion: 0.10
Nodes (45): le, anos(), area_base(), Contexto, lista(), ge, Query, Filtro da consulta + área usada no cálculo da população (UFs). (+37 more)

### Community 7 - "Rótulos do TabNet"
Cohesion: 0.08
Nodes (38): Dados salvos com rótulos oficiais do DATASUS; textos amigáveis só na exibição, N29 Dicionário de dados (fora do horizonte), Regra do óbito em investigação aplicada na consulta sobre evolucao_caso, grupo(), _limpar(), nome_amigavel(), _periodo(), Nomes amigáveis e grupos para as variáveis da ficha (tela "Outras variáveis").… (+30 more)

### Community 8 - "Mapa e indicadores do topo"
Cohesion: 0.11
Nodes (38): N10 Uso pelo teclado e leitor de tela, Lista única "Ver detalhes do município" no mapa, definirRedesenho(), esqueletoKpis(), htmlKpis(), kpi(), mostrarKpis(), PRIVADO (+30 more)

### Community 9 - "Testes da API"
Cohesion: 0.05
Nodes (3): API do dashboard e proteção do servidor local (sinan/api/)., test_canal_com_semanas_usa_o_ano_inteiro(), test_canal_usa_os_7_anos_cobertos_mais_recentes()

### Community 10 - "Consultas DuckDB"
Cohesion: 0.12
Nodes (39): api_meta(), Request, AgravoInvalido, agravos_disponiveis(), anos(), _arquivos(), contagem(), cruzamento() (+31 more)

### Community 11 - "Testes de implantação"
Cohesion: 0.10
Nodes (35): CompletedProcess, SEM_BASH_FLOCK, SEM_DOCKER, _alvos(), _bloco_caddy(), _cabecalho_caddy(), _caddyfile(), compose() (+27 more)

### Community 12 - "Testes do modo publicado"
Cohesion: 0.06
Nodes (5): parametrize, Modo publicado (SINAN_MODO=publico): domínio configurável e só leitura., test_publico_consultas_agregadas_funcionam(), test_publico_sem_fichas(), test_publico_so_aceita_origem_https_do_dominio()

### Community 13 - "Processamento dos dados (Parquet)"
Cohesion: 0.12
Nodes (34): Agravo, Conversor, _conversor(), _datas(), derivar(), gravar_parquet(), idade_em_anos(), _mapear() (+26 more)

### Community 14 - "Testes da primeira tela"
Cohesion: 0.09
Nodes (34): abrir_varios_anos(), area_do_grafico_visivel(), com_variacao_e_percentuais(), com_varios_anos(), painel_aberto(), parametrize, Primeira tela compacta (N15), no navegador de verdade: Playwright com o Chrome…, Imita dengue com dois anos baixados: variação anual, percentual de confirmados… (+26 more)

### Community 15 - "Telas do painel e SES-RR (capturas)"
Cohesion: 0.11
Nodes (33): Captura Primeira tela antes da N15 (celular), Captura Primeira tela antes da N15 (notebook), Filtros recolhidos no celular (Mostrar filtros), Captura Primeira tela depois da N15 (celular), Indicadores em duas colunas no celular, Curva semanal visível na primeira tela, Barra de filtros compacta em uma linha, Captura Primeira tela depois da N15 (notebook) (+25 more)

### Community 16 - "Serviços e montagem da API"
Cohesion: 0.13
Nodes (19): FastAPI, Receita: nova rota (ROUTERS, ctx: Filtros) e nova tela (PAGINAS, MONTADORES), Monta a aplicação: rotas da API, erros, arquivos da interface e proteção local., Cache dos resultados agregados, invalidado quando os dados mudam., Filtros do painel: lê os parâmetros da URL e monta o ``consultas.Filtro``. As…, Servidor local do dashboard: entrega a interface (pasta web/) e uma API JSON.…, Tela "Exige atenção esta semana"., Rotas da API, um arquivo por assunto. Cada um expõe um ``router`` (APIRouter). (+11 more)

### Community 17 - "Classificação e fichas em aberto"
Cohesion: 0.10
Nodes (29): anos_sem_coluna(), classificacao_disponivel(), em_aberto_60(), _fora_sem_classificacao(), Anos cujo arquivo Parquet não tem a coluna (lê só o esquema)., Condição que tira os anos cujo arquivo não tem a coluna CLASSI_FIN ("1=1" se…, ``None`` sem fichas nos anos; ``False`` se o agravo não tem classificação…, Fichas em aberto há mais de 60 dias na ``referencia`` (ver ``_em_aberto_sql``). (+21 more)

### Community 18 - "Plano de containerização"
Cohesion: 0.10
Nodes (31): Análise e roadmap (nov/2026), 1. Estado atual (stack, rotas, telas, F01-F26), Medição com dengue de Roraima no modo publicado, Modo público só leitura (SINAN_MODO=publico), Plano: containerização do painel publicado, Proxy Caddy com HTTPS automático e módulo caddy-ratelimit, compose.yaml: serviços painel, atualizar (perfil ferramentas) e proxy, Contrato entre as tarefas (imagem, usuário, /app, /dados, TZ America/Boa_Vista, porta 8501, healthcheck /api/meta) (+23 more)

### Community 19 - "Estado e lógica dos filtros"
Cohesion: 0.12
Nodes (26): Filtro "Município ou regional", Link e filtro guardado com mun em lista e reg, Aviso "Filtro aplicado" com Desfazer, Região #anuncio para leitor de tela, Plano: N30 (ISSUE #44) — data de cada ano e "Limpar todos os filtros", "Exige atenção" fica sem a linha das datas, Data do arquivo do DATASUS de cada ano no rodapé, Botão "Limpar todos os filtros" (+18 more)

### Community 20 - "Indicadores e comparação do canal"
Cohesion: 0.10
Nodes (29): Óbitos em investigação, _colunas(), faixa_ministerio(), main(), DataFrame, Compara a faixa histórica (canal endêmico) do painel com a do Ministério, para…, Q1, mediana e Q3 por semana como na NT 01/2023: sem excluir anos, quartis do…, contagem() (+21 more)

### Community 21 - "Descompressor DBC"
Cohesion: 0.10
Nodes (29): njit, _blast(), _construir(), dbc_para_dbf(), ndarray, Path, Descompressão de arquivos .DBC do DATASUS para .DBF. Formato do .DBC: o…, Descomprime ``entrada[pos_in:]`` em ``saida[pos_out:]``. Devolve a posição… (+21 more)

### Community 22 - "Listagem FTP e testes SRAG"
Cohesion: 0.11
Nodes (27): listar_ftp(), Lista os arquivos do SINAN (FTP) e do SRAG (OpenDataSUS) e salva a listagem…, ler_listagem(), listar(), paginas(), date, Endereços da página do conjunto, do mais provável ao de reserva (o nome muda…, Arquivos Parquet por ano, lidos do JSON embutido na página do OpenDataSUS. (+19 more)

### Community 23 - "Dicas e acessibilidade (N10)"
Cohesion: 0.17
Nodes (27): Subagente builder (implementação), Subagente reviewer (revisão), Subagente scout (busca), CLAUDE.md (regras do projeto), Subagentes scout, reviewer e builder, Plano: N10 (ISSUE #39) — teclado e leitor de tela, Dicas que abrem com foco, aceitam o mouse e fecham com Esc (1.4.13), Regras com decisão em funções puras sem import, testadas no node (+19 more)

### Community 24 - "Fases do roadmap"
Cohesion: 0.14
Nodes (29): Comitê de Ética (Resolução CNS 510/2016, CEP da UFRR), Conferência pendente: município × semana contra o TabNet, Fase 1 (entregue), Fase 2 (entregue), Fase 3 (entregue; N12 e N13 com método provisório), Marco Civil e guarda de logs, 5.1 Matriz impacto × esforço, N02 Login e perfis de acesso (+21 more)

### Community 25 - "Rotas de dados e inventário"
Cohesion: 0.12
Nodes (23): BaseModel, field_validator, post, api_atualizar(), api_dados(), api_listar_ftp(), api_remover(), api_status() (+15 more)

### Community 26 - "Testes de acessibilidade no navegador"
Cohesion: 0.14
Nodes (27): _abrir_piramide(), _clicar_barra_com_casos(), Teclado e leitor de tela (N10, ISSUE #39), no navegador de verdade: Playwright…, Clica no meio da maior barra feminina da pirâmide (o Plotly recebe o clique…, test_ano_com_um_ano_so_no_periodo_nao_filtra(), test_botao_da_tabela_filtra_depois_de_trocar_o_tema(), test_clique_do_mouse_abaixo_da_dobra_traz_o_aviso_para_a_tela(), test_clique_do_mouse_e_anunciado_numa_regiao_viva_fixa() (+19 more)

### Community 27 - "Barra de filtros e favoritos"
Cohesion: 0.16
Nodes (24): N17 Link com os filtros, Recorte completo em texto (recorteTexto), copiarLink(), htmlCabecalho(), htmlDatas(), htmlRodape(), htmlFavoritos(), htmlContagem() (+16 more)

### Community 28 - "Regionais, óbitos e incidência"
Cohesion: 0.11
Nodes (27): Plano: N18 (ISSUE #40) — vários municípios e regionais de saúde, Base Territorial do DATASUS, referencia/regionais_saude.csv (município → regional), A tela converte a regional em lista de municípios (mun=a,b,c), Soma por regional na tabela, no mapa e na exportação, Plano: N26 (ISSUE #43) — óbitos em investigação e incidência por sexo e idade, Incidência com filtro de sexo ou faixa etária, POPSVS: estimativas populacionais por município, idade e sexo (DATASUS/RIPSA) (+19 more)

### Community 29 - "Canal endêmico e cobertura"
Cohesion: 0.09
Nodes (27): api_atencao(), Filtros, get, atencao(), atencao_item(), canal_endemico(), filtro_da_serie(), _item_sem_nivel() (+19 more)

### Community 30 - "Qualidade e filtro das consultas"
Cohesion: 0.12
Nodes (25): colunas(), _data_sql(), _em_aberto_sql(), _ler_prazos(), _prazos_sql(), date, qualidade(), qualidade_por_unidade() (+17 more)

### Community 31 - "Tela Atualizar dados (capturas)"
Cohesion: 0.10
Nodes (26): Captura Atualizar dados (celular), Explicação em 3 passos (internet, filtra, offline), Seletor de download (UFs, anos, agravos), Tela Atualizar dados, Captura Atualizar dados (tema claro), Captura Atualizar dados (tema escuro), Botões de exportação (Excel, CSV), Captura Dados e exportação (celular) (+18 more)

### Community 32 - "Baixar e atualizar dados"
Cohesion: 0.13
Nodes (23): Aviso, _anos(), main(), Baixa e trata os dados do SINAN pelo terminal (precisa de internet). Sem…, limpar(), _executar(), iniciar(), Começa a atualização. Devolve False se já houver uma em andamento. (+15 more)

### Community 33 - "Início da interface e impressão"
Cohesion: 0.20
Nodes (23): Plano: N22 — Imagem dos gráficos, impressão e aviso de andamento (ISSUE #36), Aviso "Preparando o arquivo..." na exportação, beforeprint síncrono: limite do menu do navegador, Ficha completa (csv_completo) com download direto, Folha web/css/impressao.css importada por último, Impressão e PDF limpos da tela (Imprimir, Ctrl+P), Largura dos gráficos calculada para o A4 (classe imprimindo), Plotly.toImage sobre cópia profunda da figura (+15 more)

### Community 34 - "Filtros favoritos e link"
Cohesion: 0.18
Nodes (23): Plano: N24 (ISSUE #45) — filtros favoritos, só no navegador, Favorito guarda o link e abre pelo mesmo caminho do link recebido, Aviso quando o favorito não abre igual, Filtros favoritos na barra (salvar, abrir, apagar), guardar.gravar devolve se gravou, Favoritos só no navegador, sem conta nem rota no servidor, abrir(), apagar() (+15 more)

### Community 35 - "Tabulação cruzada"
Cohesion: 0.14
Nodes (24): Plano: N19 (ISSUE #48) — tabulação cruzada, Uma consulta só (cruzamento), com o mesmo filtro do painel, Limite de 100 colunas e 50 mil células, sem corte silencioso, Ordem oficial do TabNet, "Não informado" no fim e "1 a 4" no lugar de "1-4", Tabulação fora do cache, Tabulação só no modo local: rota não registrada e tela oculta no publicado, Tela "Tabulação cruzada" (linhas × colunas, totais e CSV), _csv() (+16 more)

### Community 36 - "Histórico do canal endêmico"
Cohesion: 0.18
Nodes (24): anos_do_canal(), faixa_esperada(), Anos do histórico de cada série, marcando os epidêmicos; só séries com anos…, Quartis (lineares) dos casos por semana nos anos usados de cada série; semana…, _t(), test_agravo_raro_mediana_zero_nao_exclui(), test_ano_coberto_sem_registro_vale_zero(), test_cada_municipio_usa_a_sua_cobertura() (+16 more)

### Community 37 - "Testes da tabulação cruzada"
Cohesion: 0.14
Nodes (23): campo(), celulas(), cli(), pasta(), pedir(), fixture, parametrize, Tabulação cruzada (N19, ISSUE #48), com fichas inventadas. (+15 more)

### Community 38 - "SRAG (OpenDataSUS)"
Cohesion: 0.11
Nodes (22): Array, ChunkedArray, Conferência pendente: SRAG 2019 a 2023 e Brasil inteiro, Plano: SRAG (SIVEP-Gripe) no modo local, Imports sem ciclo: srag não importa download, OpenDataSUS (dataset srag-2019-a-2026), SIVEP-Gripe (SRAG), ParquetFile (+14 more)

### Community 39 - "Gráficos da visão geral e perfil"
Cohesion: 0.16
Nodes (21): Plano: N21 (ISSUE #42) — clicar no gráfico para filtrar, Filtrar pelo teclado na tabela "Ver em tabela", Clique no gráfico ou no mapa aplica o filtro, Ouvinte do clique ligado uma vez por elemento (el._clique), No celular, só o segundo toque na mesma barra filtra, botaoImagem(), CFG, dicaFiltro() (+13 more)

### Community 40 - "README, painel.sh e referências"
Cohesion: 0.23
Nodes (20): ajuda(), avisar_endereco(), cmd_atualizar_dados(), cmd_conferir(), cmd_implantar(), cmd_logs(), cmd_status(), conferir_dominio() (+12 more)

### Community 41 - "Testes da qualidade por unidade"
Cohesion: 0.18
Nodes (19): _confere_soma(), dados_unidade(), _gravar(), _linhas(), parametrize, Prazos e fichas em aberto por unidade notificadora (ISSUE #50): só no modo…, A soma das unidades é o que os quadros da tela mostram, e a mesma conta de…, test_agravo_sem_classificacao_final() (+11 more)

### Community 42 - "Roteador, ícones e alertas"
Cohesion: 0.17
Nodes (19): web/index.html (casca da interface), Área de conteúdo (#pagina, #anuncio para leitor de tela, pular para o conteúdo), Script de tema antes do desenho (evita piscar), htmlAlertas(), htmlClique(), ligarAlertas(), limparGraficos(), ico() (+11 more)

### Community 43 - "Respostas e segurança da API"
Cohesion: 0.12
Nodes (17): Exception, Response, anexo(), _converter(), erro(), ErroUsuario, json_resp(), DataFrame (+9 more)

### Community 44 - "Alerta por município"
Cohesion: 0.19
Nodes (20): alerta_municipios(), A semana está no intervalo de semanas do filtro (sem intervalo, qualquer uma)., (semana de referência, nível de cada município da área); ``alerta`` None quando…, semana_no_intervalo(), _alerta(), _hist(), _Mundo, Dados sintéticos no lugar das consultas: {cod6: uf}, casos por (cod6, ano_epi,… (+12 more)

### Community 45 - "Regras do CLAUDE.md"
Cohesion: 0.12
Nodes (19): Variáveis sensíveis por município (CAMPOS_SENSIVEIS / Contexto.restrito), Fluxo de commits e branches (feature/* a partir da develop, PR), Instruções do projeto (CLAUDE.md), Interface em módulos JS nativos, sem build e sem CDN, Modo local (padrão, offline, .bat), Modo publicado (SINAN_MODO=publico), Ordenação com desempate em consultas paginadas, Política de licenças permissivas (sem GPL/AGPL; exceção ISSUE #26) (+11 more)

### Community 46 - "Testes dos favoritos"
Cohesion: 0.24
Nodes (18): abrir_menu(), aviso(), escolher_sexo(), guardar_e_recarregar(), parametrize, Filtros favoritos (N24, ISSUE #45), no navegador de verdade: Playwright com o…, Põe ``valor`` direto no navegador (como um conteúdo antigo ou estragado) e abre…, salvar() (+10 more)

### Community 47 - "Testes das consultas"
Cohesion: 0.15
Nodes (18): indicadores(), Números do topo das telas: notificações, casos, incidência, letalidade..., Variação % do último ano do filtro sobre as mesmas semanas epidemiológicas de…, variacao_ano_anterior(), populacao(), _populacao_do_filtro(), Tabela de população que corresponde aos casos (com sexo ou faixa, a do grupo) e…, Soma da população dos anos selecionados (pessoas-ano) da área filtrada; 0 se… (+10 more)

### Community 48 - "Testes do link com filtros"
Cohesion: 0.20
Nodes (16): js(), mod(), fixture, Link com os filtros (web/js/nucleo/link.js), rodado com o node. O módulo é…, test_ida_e_volta(), test_link_antigo_com_um_municipio(), test_link_substitui_o_recorte_inteiro(), test_lista_de_municipios() (+8 more)

### Community 49 - "Compose e teste de segurança"
Cohesion: 0.15
Nodes (16): Público: profissionais de saúde; texto em português simples, Healthcheck via /api/meta, Logs json-file com tamanho limitado, Rede interna sem saída para a internet, Serviço atualizar (perfil ferramentas, pull_policy never), Serviço painel (Uvicorn, rede interna), Serviço proxy (Caddy, portas 80/443), Teste de segurança do painel publicado (dez/2026) (+8 more)

### Community 50 - "Plano de roadmap e fichas"
Cohesion: 0.12
Nodes (17): Plano: análise e roadmap de features, Benchmark (TabNet/TabWin, InfoDengue, painel arboviroses MS, Metabase, Power BI), Dois modos de uso (local e publicado), Fichas N01..N22 de novas funcionalidades, Tabela de riscos de publicação por rota, Plano: Fase 0 publicação só de leitura, Contorno do mapa sem cópias por combinação (N04), Inventário gravado de forma segura (escrita atômica) (+9 more)

### Community 51 - "Tela Distribuição territorial"
Cohesion: 0.20
Nodes (17): Distribuicao territorial (tema claro) screenshot, Mapa do municipio (Incidencia / Casos confirmados), Painel lateral do municipio com botao Ver perfil dos casos, Tabela Municipios selecionados (busca e exportacao), Tela Distribuicao territorial (Mapa e municipios), Distribuicao territorial (tema escuro) screenshot, Aviso de dados preliminares do ano corrente, Barra de filtros (Agravo, Periodo, Municipio, Contar por, Mais filtros) (+9 more)

### Community 52 - "Testes da variação (JS)"
Cohesion: 0.20
Nodes (15): js(), mod(), fixture, parametrize, Texto da variação em relação ao ano anterior (web/js/nucleo/variacao.js),…, test_arredonda_para_zero_e_igual(), test_arredondamento_simetrico(), test_aumento() (+7 more)

### Community 53 - "Filtro por semanas e Issue #30"
Cohesion: 0.17
Nodes (15): Plano: Issue #30 — fechar o que falta do canal endêmico (D1–D6), cq.anos_sem_coluna (anos cujo arquivo não tem CLASSI_FIN), classificacao_disponivel (agravo tem classificação?), Raiz em processar.py: lote vazio também grava confirmado=True, D1: quartis lineares, até 7 anos, mínimo 5 válidos, D6: divergência em classificacao_disponivel e em_aberto_60 (lote todo Notificado), Indicador em_aberto_60 (fichas em aberto há mais de 60 dias), Issue #30: canal endêmico (+7 more)

### Community 54 - "Qualidade por unidade notificadora"
Cohesion: 0.22
Nodes (16): Plano: ISSUE #50 — qualidade e casos em aberto por unidade notificadora, Exportação das unidades em Excel (formato=unidades), Prazo ou classificação indisponível é "–", nunca 0%, Fichas em aberto seguem o período e os filtros da tela, Por unidade só no modo local; no publicado as chaves não existem, Tabela por unidade notificadora (prazos e fichas em aberto há mais de 60 dias), Uma regra só para os quadros e a tabela (_prazos_sql, _em_aberto_sql), api_mapa() (+8 more)

### Community 55 - "Fixtures do modo publicado"
Cohesion: 0.15
Nodes (16): criar_app(), cliente_publico(), cliente_publico_com_srag(), municipio(), municipios_da_regional(), publico_dengue(), fixture, Um município da amostra com casos. (+8 more)

### Community 56 - "Testes do nome do arquivo"
Cohesion: 0.21
Nodes (14): js(), mod(), fixture, parametrize, Nomes de arquivo baixados e salvos pelo painel (web/js/nucleo/arquivo.js),…, test_nome_da_imagem(), test_nome_da_imagem_limita_tamanho(), test_nome_da_imagem_vazio() (+6 more)

### Community 57 - "Testes das faixas do mapa"
Cohesion: 0.26
Nodes (14): f(), js(), mod(), fixture, Faixas de cor do mapa (web/js/nucleo/faixas.js), rodadas com o node. O módulo é…, test_classe(), test_classe_acima_da_ultima_faixa_fica_na_ultima(), test_decimais_da_incidencia() (+6 more)

### Community 58 - "Ideias da comparação com a SES-RR"
Cohesion: 0.19
Nodes (15): Tela "Exige atenção esta semana" (#56, PR #69), P5: ideias da comparação com a SES-RR, Modo local (dois cliques, offline), Nome das unidades pelo CNES (item 28, pendente), Indicadores de qualidade por prazo (#58, PR #63), Qualidade e casos em aberto por unidade notificadora (#50, PR #111), Recortes indígena e de fronteira (#51, PR #114), Supressão de contagens menores que 5 (item 29, #53) (+7 more)

### Community 59 - "Semanas incompletas e InfoDengue"
Cohesion: 0.22
Nodes (15): InfoDengue (Fiocruz/FGV), N14 descartada; link para o InfoDengue do município, N14 Estimativa das últimas semanas (descartada), Faixa de semanas incompletas na curva (#49, PR #113), Atraso dos dados do FTP DATASUS, Faixa de semanas incompletas, Plano: ISSUE #49 — faixa de semanas incompletas na curva, 4 semanas contadas da data de referência dos dados (+7 more)

### Community 60 - "Registros e exportação"
Cohesion: 0.17
Nodes (15): ge, Query, api_exportar(), api_registros(), Filtros, get, Request, Mesmo texto da tela (web/js/nucleo/incidencia.js): com semanas, a incidência é… (+7 more)

### Community 61 - "Rotas de variáveis e filtros"
Cohesion: 0.14
Nodes (15): Request, No site publicado, bases que não são do SINAN (ex.: SRAG) não respondem., so_local(), api_variaveis(), api_variavel(), Filtros, ge, get (+7 more)

### Community 62 - "Testes do baixar (JS)"
Cohesion: 0.23
Nodes (14): pasta(), fixture, parametrize, Download com aviso de andamento (``baixar`` em web/js/nucleo/api.js), rodado…, rodar(), test_baixar_conexao_cai_durante_o_corpo(), test_baixar_depois_de_erro_libera_novo_pedido(), test_baixar_desabilita_todos_os_controles_durante() (+6 more)

### Community 63 - "Testes da tabela do gráfico"
Cohesion: 0.23
Nodes (13): js(), fixture, Tabela de dados de cada gráfico (web/js/nucleo/tabela-grafico.js), rodada com o…, test_categoria_repetida_vira_uma_linha(), test_curva_semanal_no_formato_de_visao_js(), test_horizontal_usa_customdata(), test_inicio_corta_as_semanas_antes_do_intervalo(), test_limites_dao_zero_ate_a_semana_encerrada_e_sem_dado_depois() (+5 more)

### Community 64 - "Semanas encerradas e "Ver em tabela""
Cohesion: 0.16
Nodes (13): Zero até a última semana encerrada, traço depois (limites), "Ver em tabela" começa na semana inicial (opção inicio), anos_epi_cobertos(), Anos epidemiológicos Y com Y e Y+1 baixados (parte dos casos de Y chega em…, Número da última semana epidemiológica de ``ano`` (52 ou 53)., {ano epidemiológico: última semana com contagem completa} na série semanal do…, semanas_do_ano(), semanas_encerradas() (+5 more)

### Community 65 - "Fase 0 e publicação"
Cohesion: 0.23
Nodes (13): Atualização semanal por cron (baixar_dados.py / atualizar_servidor.sh), 2. Diagnóstico e lacunas (G01-G27), Fase 0 revisada (pré-requisitos de publicação), N01 Endereço público configurável, N03 Área aberta só com números agregados, N04 Limites de exportação e de pedidos, N05 Erros sem detalhes internos, N08 Textos para quem acessa pela internet (+5 more)

### Community 66 - "Roadmap e pendências por prioridade"
Cohesion: 0.21
Nodes (13): Agravos e UFs do site publicado (#31), Escolha provisória: dengue, chikungunya e zika de Roraima, 9 anos guardados, Tamanho do download por agravo e ano (arquivos nacionais do DATASUS), Validação do canal endêmico (#30), Exclusão de anos epidêmicos (>1,5× mediana, CANAL_EPIDEMICO), Boletim de Monitoramento 03/2026 da SES-RR, Canal endêmico por quartis (faixa esperada), scripts/comparar_canal.py (+5 more)

### Community 67 - "Semana de referência do alerta"
Cohesion: 0.19
Nodes (13): data_referencia(), date, A mais antiga entre a data dos arquivos e a última notificação (a que existir)., Semana epidemiológica (domingo a sábado) que contém ``data`` menos 7 dias: já…, A semana da data de referência (mesmo em curso) e as 3 anteriores: ainda…, Todos os anos de notificação em que caem fichas da semana estão baixados., semana_coberta(), semana_referencia() (+5 more)

### Community 68 - "Testes comparar canal"
Cohesion: 0.33
Nodes (12): DataFrame, Faixa com os parâmetros do Ministério (scripts/comparar_canal.py), com números…, {ano: {semana: casos}} -> ano_epi, sem_epi, casos., _semana(), _serie(), test_incidencia(), test_incidencia_sem_populacao_de_um_ano_avisa(), test_janela_de_cinco_semanas() (+4 more)

### Community 69 - "Testes consultar DNS"
Cohesion: 0.19
Nodes (9): fixture, scripts/consultar_dns.py: pergunta A/AAAA direto ao servidor DNS, sem…, Resposta com a mesma pergunta e os registros pedidos, com o nome comprimido…, Servidor DNS de mentira em 127.0.0.1 que responde 200.1.2.3 para A e nada para…, _resposta(), servidor_dns(), test_dominio_inexistente_nao_tem_ips(), test_erro_do_servidor_e_falta_de_resposta() (+1 more)

### Community 70 - "Proteção local (ASGI)"
Cohesion: 0.21
Nodes (7): ASGIApp, Segurança da API (SQL parametrizado, validar_agravo, ProtecaoLocal), Receive, Scope, Send, ProtecaoLocal, Middleware ASGI que recusa pedidos que não vieram do próprio dashboard. -…

### Community 71 - "README e implantação na VPS"
Cohesion: 0.26
Nodes (12): Implantação na VPS do PRISM (11/12/2026), N26 Óbitos em investigação e incidência por sexo e idade, Febre do Oropouche ausente do FTP (#55), Atualização semanal pelo cron (segunda às 3h), painel.sh conferir (máquina pronta para a implantação), Cópias de segurança: guardar só o .env, README Dashboard SINAN, Fontes de dados: FTP DATASUS SINAN, OpenDataSUS SRAG, TabNet (rótulos e países), IBGE (+4 more)

### Community 72 - "Download do SRAG"
Cohesion: 0.20
Nodes (9): OSError, baixar(), Path, Baixa o Parquet do SRAG; só fica com o nome final quando chega inteiro., Resposta falsa do urllib: entrega ``partes`` e depois levanta ``erro`` (se…, _Resposta, test_atualizar_srag_usa_o_caminho_proprio(), test_baixar_completo() (+1 more)

### Community 73 - "Testes de rotas diversas"
Cohesion: 0.18
Nodes (11): parametrize, test_exportar(), test_exportar_municipios_diz_a_unidade_da_incidencia(), test_mapa_sem_incidencia_quando_filtro_nao_combina(), test_mapa_sem_suavizada_quando_filtro_nao_combina(), test_nome_do_arquivo_exportado_diz_as_semanas(), test_paineis(), test_remover_valida_itens() (+3 more)

### Community 74 - "Testes do estado da dica"
Cohesion: 0.29
Nodes (9): js(), fixture, Estado da dica flutuante (web/js/nucleo/estado-dica.js), rodado com o node como…, test_esc_fecha_mesmo_com_foco_e_mouse(), test_foco_abre(), test_ids_preservados(), test_mouse_em_outro_alvo_vence(), test_mouse_fora_nao_fecha_a_do_foco() (+1 more)

### Community 75 - "Taxa suavizada"
Cohesion: 0.31
Nodes (9): Taxa suavizada para municípios pequenos (#57, PR #64), Incidência por 100 mil hab./ano suavizada pelo método bayesiano empírico…, taxa_suavizada(), parametrize, test_puxa_municipio_pequeno_para_a_media(), test_sem_casos_na_area_da_zero(), test_sem_populacao_fica_vazio_e_nao_entra_na_media(), test_sem_populacao_valida() (+1 more)

### Community 76 - "Regionais de saúde e novos indicadores"
Cohesion: 0.22
Nodes (10): DuckDBPyConnection, anos_populacao_sexo_idade(), conexao(), _conexao_base(), Primeiro e último ano do arquivo de população por sexo e idade., Banco em memória com as tabelas de referência, criado uma única vez., Um cursor por thread, todos ligados ao mesmo banco (o servidor atende em várias…, ultima_notificacao() (+2 more)

### Community 77 - "Download pelo FTP do DATASUS"
Cohesion: 0.27
Nodes (9): FTP, _ano(), baixar_arquivo(), _conectar(), _listar_sinan(), Path, Download dos arquivos .dbc do FTP do DATASUS., Baixa um .dbc com retomada em caso de queda de conexão. (+1 more)

### Community 78 - "Testes do tema"
Cohesion: 0.31
Nodes (7): contraste(), _luz(), parametrize, Contraste das cores do tema (fórmula da WCAG), nos temas claro e escuro., test_contraste_do_texto(), test_contraste_dos_graficos(), test_formula_de_contraste()

### Community 79 - "Testes da impressão"
Cohesion: 0.36
Nodes (8): pasta(), fixture, Preparação da impressão (web/js/componentes/impressao.js), rodada com o node.…, rodar(), test_clique_duplo_imprime_uma_vez_e_preparado(), test_falha_no_redesenho_volta_a_tela_como_estava(), test_imprimir_prepara_antes(), test_restaurar_volta_o_tema()

### Community 80 - "Rotas das telas e data dos arquivos"
Cohesion: 0.32
Nodes (8): data_ftp em dois formatos, lida por data_do_arquivo, data_do_arquivo(), data_dos_arquivos(), date, Data de geração do arquivo do DATASUS (``data_ftp``) de um item do inventário,…, Maior data de geração dos arquivos do DATASUS do agravo, ou None., registrar_inventario(), test_data_dos_arquivos()

### Community 81 - "Consulta DNS"
Cohesion: 0.39
Nodes (7): consultar(), ips_da_resposta(), main(), pergunta(), _pular_nome(), Pergunta os IPs (A e AAAA) de um domínio direto a servidores DNS. Usado pelo…, IPs dos registros A/AAAA. Domínio inexistente devolve vazio; outro erro do…

### Community 82 - "Testes do InfoDengue"
Cohesion: 0.36
Nodes (6): js(), fixture, parametrize, Endereço do InfoDengue (web/js/nucleo/infodengue.js), rodado com o node como o…, test_arboviroses(), test_sem_link()

### Community 83 - "Release v0.1.0-pilot"
Cohesion: 0.38
Nodes (7): Plano: release em rascunho v0.1.0-pilot, git archive aplica .gitattributes (*.bat eol=crlf) no zip, Notas da release em português simples para profissionais de saúde, Release em rascunho v0.1.0-pilot (pré-release, alvo SHA de origin/main), Versão 0.1.0 no pyproject.toml e uv.lock, SinanLizando (nome do painel), Sidebar com marca SinanLizando, #nav e seletor de tema

### Community 84 - "Inicializador do painel"
Cohesion: 0.43
Nodes (6): abrir_quando_pronto(), main(), porta_livre(), Abre o dashboard no navegador (funciona sem internet)., migrar_arquivos(), Atualiza Parquets gravados pela versão 1.0 para os nomes de colunas atuais.

### Community 85 - "Processamento do SRAG"
Cohesion: 0.33
Nodes (7): caminho_parquet(), processar(), Converte o Parquet nacional do SRAG no Parquet do painel. Devolve o número de…, test_processar_dbc_filtra_ufs(), parametrize, test_processar_srag_filtra_uf_e_deriva(), test_processar_srag_uf_sem_casos_gera_arquivo_vazio()

### Community 86 - "Testes da unidade da incidência"
Cohesion: 0.38
Nodes (5): js(), fixture, Unidade da incidência (web/js/nucleo/incidencia.js), rodado com o node. O…, test_com_semanas_e_acumulada_nelas(), test_sem_semanas_continua_igual()

### Community 87 - "Testes atenção no publicado"
Cohesion: 0.33
Nodes (7): _dois_acima(), test_atencao_publico_com_municipio_sem_sensiveis(), test_atencao_publico_municipio_oculta_pendencias_sem_historico(), test_atencao_publico_oculta_contagens_municipais(), test_atencao_publico_ordem_nao_entrega_numeros(), test_atencao_publico_sem_srag(), usefixtures

### Community 88 - "Logo do painel"
Cohesion: 0.47
Nodes (6): Logo Dashboard SINAN (SVG final, Inkscape 242x242), Logo Dashboard SINAN (raster JPEG), Logo Dashboard SINAN (rascunho SVG 500x500), Cruz da saude (logo motif), Curva epidemica (logo motif), Logo do painel (web/img/logo.svg)

### Community 89 - "Cache de resultados agregados"
Cohesion: 0.33
Nodes (6): Cache só com resultados agregados, memo(), Data do inventário: muda sempre que um arquivo é baixado ou removido., Devolve o valor guardado para ``chave`` ou calcula e guarda (LRU)., _versao(), T

### Community 90 - "Catálogo de agravos"
Cohesion: 0.47
Nodes (5): Agravo, nome(), obter(), Catálogo dos agravos disponíveis no FTP do SINAN. Para cada código de arquivo…, test_meta_informa_a_fonte_de_cada_agravo()

### Community 91 - "Testes de toque na pirâmide"
Cohesion: 0.50
Nodes (5): _celular_na_piramide(), Contexto de tela de toque na pirâmide e o centro da maior barra feminina., test_no_toque_o_primeiro_toque_antigo_nao_vale_mais(), test_no_toque_o_primeiro_toque_mostra_o_valor_e_o_segundo_filtra(), _toque_so_mostra_o_valor()

### Community 92 - "Testes de imports"
Cohesion: 0.40
Nodes (5): _exportados(), parametrize, Path, test_imports_existem(), test_sem_codigo_embutido()

### Community 93 - "Testes do menu"
Cohesion: 0.40
Nodes (5): _paginas(), (id, seção) na ordem do menu, lidos de PAGINAS em nucleo/estado.js., test_atencao_e_a_primeira_da_analise(), test_menu_poe_variaveis_no_fim_como_avancado(), test_qualidade_no_menu_depois_do_perfil()

### Community 94 - "Arquivos da interface"
Cohesion: 0.50
Nodes (3): ArquivosInterface, Arquivos da pasta web/ sempre conferidos com o servidor ("no-cache"). A…, StaticFiles

### Community 95 - "Rota Exige atenção"
Cohesion: 0.50
Nodes (4): nivel_alerta(), Series, acima" (casos > q3), "abaixo" (casos < q1) ou "dentro" da faixa histórica., test_nivel_alerta()

### Community 96 - "Testes do motivo do canal"
Cohesion: 0.50
Nodes (4): test_canal_com_faixa_nao_tem_motivo_e_marca_ano_coberto(), test_canal_motivo_poucos_anos_validos(), test_canal_motivo_sem_cobertura(), _visao_canal()

### Community 97 - "Testes atenção (JS)"
Cohesion: 0.50
Nodes (4): _atencao_js(), test_atencao_erro_de_pedido_antigo_nao_escreve(), test_atencao_nao_se_aplica_so_com_calculo(), test_atencao_total_do_item_nao_depende_de_contagens_ocultas()

### Community 98 - "Erros de validação em português"
Cohesion: 0.67
Nodes (3): RequestValidationError, _mensagem_validacao(), Erros de validação do FastAPI em português e numa linha só.

### Community 99 - "Pasta de dados"
Cohesion: 0.67
Nodes (3): _pasta_dados(), Path, Pasta dos dados: ``SINAN_DADOS`` ou ``dados/`` dentro do projeto.

### Community 100 - "Fixture do servidor publicado"
Cohesion: 0.67
Nodes (3): publicado(), fixture, Põe o servidor de teste, que roda neste mesmo processo, no modo publicado.

### Community 101 - "Fixtures do navegador"
Cohesion: 0.67
Nodes (3): endereco(), navegador(), fixture

### Community 102 - "Testes da lista de municípios"
Cohesion: 0.67
Nodes (3): escolher(), Escolhe ``valor`` na lista de município e espera a tela ser redesenhada., test_regional_e_varios_municipios()

## Ambiguous Edges - Review These
- `Measure toggle (Confirmados / Prováveis / Notificações)` → `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)`  [AMBIGUOUS]
  docs/analise/capturas/ses-rr-arboviroses.png · relation: conceptually_related_to
- `Painel lateral do municipio com botao Ver perfil dos casos` → `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)`  [AMBIGUOUS]
  images/distribuicao territorial branco.png · relation: conceptually_related_to

## Knowledge Gaps
- **68 isolated node(s):** `Subagente scout (busca)`, `COLUNAS`, `CHAVES`, `CONTAGENS`, `LISTAS` (+63 more)
  These have ≤1 connection - possible missing edges or undocumented components.
- **12 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What is the exact relationship between `Measure toggle (Confirmados / Prováveis / Notificações)` and `SES-RR Arboviroses Portal (Power BI landing: dengue, chikungunya, oropouche, zika cards)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **What is the exact relationship between `Painel lateral do municipio com botao Ver perfil dos casos` and `Cartoes de indicadores (Notificacoes, Confirmados, Incidencia, Obitos, Letalidade, Hospitalizados)`?**
  _Edge tagged AMBIGUOUS (relation: conceptually_related_to) - confidence is low._
- **Why does `Análise e roadmap (nov/2026)` connect `Plano de containerização` to `Fase 0 e publicação`, `Roadmap e pendências por prioridade`, `Início da interface e impressão`, `Filtros favoritos e link`, `Tabulação cruzada`, `SRAG (OpenDataSUS)`, `Gráficos da visão geral e perfil`, `Recortes indígena e de fronteira`, `Regras do CLAUDE.md`, `Telas do painel e SES-RR (capturas)`, `Plano de roadmap e fichas`, `Estado e lógica dos filtros`, `Filtro por semanas e Issue #30`, `Dicas e acessibilidade (N10)`, `Fases do roadmap`, `Ideias da comparação com a SES-RR`, `Semanas incompletas e InfoDengue`, `Regionais, óbitos e incidência`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Why does `Filtro` connect `Indicadores e comparação do canal` to `Semanas encerradas e "Ver em tabela"`, `Testes de navegador (semanas, unidade, tabulação)`, `Tabulação cruzada`, `Semana de referência do alerta`, `Fixtures de teste e variação`, `Testes da tela Exige atenção`, `Histórico do canal endêmico`, `Testes da tabulação cruzada`, `Consultas DuckDB`, `Alerta por município`, `Regionais de saúde e novos indicadores`, `Registros e exportação`, `Testes das consultas`, `Classificação e fichas em aberto`, `Filtro por semanas e Issue #30`, `Regionais, óbitos e incidência`, `Canal endêmico e cobertura`, `Qualidade e filtro das consultas`?**
  _High betweenness centrality (0.052) - this node is a cross-community bridge._
- **Why does `_bloco_caddy()` connect `Testes de implantação` to `Consultas DuckDB`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Análise e roadmap (nov/2026)` (e.g. with `Captura Primeira tela antes da N15 (celular)` and `Captura Primeira tela antes da N15 (notebook)`) actually correct?**
  _`Análise e roadmap (nov/2026)` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Subagente scout (busca)`, `COLUNAS`, `CHAVES` to the rest of the system?**
  _68 weakly-connected nodes found - possible documentation gaps or missing edges._