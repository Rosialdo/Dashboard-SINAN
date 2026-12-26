"""Interface (web/js): confere que os módulos se encaixam, sem precisar de navegador.

Um import com nome errado só quebraria ao abrir a página; aqui ele vira teste.
"""

import re
from pathlib import Path

import pytest

WEB = Path(__file__).parents[1] / "web"
MODULOS = sorted((WEB / "js").rglob("*.js"))

_IMPORT = re.compile(r'^import\s+(?:\{([^}]*)\}|\*\s+as\s+\w+)\s+from\s+"([^"]+)";', re.M)
_EXPORT_DECL = re.compile(r"^export\s+(?:async\s+)?(?:function\*?|const|let|class)\s+([\w$]+)", re.M)
_EXPORT_LISTA = re.compile(r"^export\s+\{([^}]*)\}", re.M)


def _exportados(arquivo: Path) -> set[str]:
    texto = arquivo.read_text(encoding="utf-8")
    nomes = set(_EXPORT_DECL.findall(texto))
    for lista in _EXPORT_LISTA.findall(texto):
        nomes |= {p.split(" as ")[-1].strip() for p in lista.split(",") if p.strip()}
    return nomes


def test_ha_modulos():
    assert (WEB / "js" / "main.js") in MODULOS
    assert len(MODULOS) > 10


@pytest.mark.parametrize("arquivo", MODULOS, ids=lambda p: p.relative_to(WEB).as_posix())
def test_imports_existem(arquivo):
    texto = arquivo.read_text(encoding="utf-8")
    for nomes, origem in _IMPORT.findall(texto):
        alvo = (arquivo.parent / origem).resolve()
        assert origem.startswith("."), f"{origem}: use caminho relativo (sem internet não há CDN)"
        assert alvo.exists(), f"{arquivo.name} importa {origem}, que não existe"
        if nomes:
            faltando = {n.split(" as ")[0].strip() for n in nomes.split(",") if n.strip()} - _exportados(alvo)
            assert not faltando, f"{arquivo.name} importa {faltando} de {origem}, que não exporta"


def test_index_carrega_main_como_modulo():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert '<script type="module" src="/static/js/main.js"></script>' in html
    assert "app.js" not in html


def test_index_aplica_o_tema_antes_do_css():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    tema = '<script src="/static/js/tema-inicial.js"></script>'
    assert tema in html
    assert html.index(tema) < html.index('<link rel="stylesheet"')  # senão a página "pisca" no tema errado


_ATRIBUTO_EVENTO = re.compile(r"""\son[a-z]+\s*=\s*["'`]""", re.I)


@pytest.mark.parametrize("arquivo", [WEB / "index.html", *MODULOS], ids=lambda p: p.relative_to(WEB).as_posix())
def test_sem_codigo_embutido(arquivo):
    # o site publicado só roda scripts de arquivo (Content-Security-Policy "script-src 'self'" no Caddyfile):
    # <script> sem src, onclick="..." ou javascript: funcionariam no computador e quebrariam só no site
    texto = arquivo.read_text(encoding="utf-8")
    assert not _ATRIBUTO_EVENTO.search(texto), "use addEventListener em vez de onclick=\"...\""
    assert "javascript:" not in texto.lower()
    assert not re.search(r"<script(?![^>]*\ssrc=)[^>]*>", texto), "<script> embutido: coloque o código num arquivo"


def test_servidor_entrega_os_modulos(cliente):
    for arquivo in MODULOS:
        caminho = "/static/" + arquivo.relative_to(WEB).as_posix()
        r = cliente.get(caminho)
        assert r.status_code == 200, caminho
        assert "javascript" in r.headers["content-type"], caminho
        # sempre confere com o servidor: evita misturar módulos de versões diferentes
        assert r.headers["cache-control"] == "no-cache", caminho


# ---------------------------------------------------------------- estilos (web/css)
ESTILOS = sorted((WEB / "css").rglob("*.css"))
_IMPORT_CSS = re.compile(r'@import\s+url\("([^"]+)"\);')


def test_index_carrega_os_estilos():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert '<link rel="stylesheet" href="/static/css/main.css">' in html
    assert "app.css" not in html


def test_todo_css_esta_importado_e_existe():
    principal = WEB / "css" / "main.css"
    importados = [(principal.parent / i).resolve() for i in _IMPORT_CSS.findall(principal.read_text(encoding="utf-8"))]
    assert all(p.exists() for p in importados), "main.css importa arquivo que não existe"
    soltos = {p.resolve() for p in ESTILOS} - set(importados) - {principal.resolve()}
    assert not soltos, f"arquivos CSS que ninguém importa: {sorted(p.name for p in soltos)}"
    # o tema vem primeiro: os outros arquivos usam as variáveis de cor dele
    assert importados[0].name == "tema.css"


def test_servidor_entrega_os_estilos(cliente):
    for arquivo in ESTILOS:
        r = cliente.get("/static/" + arquivo.relative_to(WEB).as_posix())
        assert r.status_code == 200 and "text/css" in r.headers["content-type"], arquivo.name


_PAGINA = re.compile(r'^\s*"([\w-]+)":\s*\{[^}]*secao:\s*"([^"]+)"', re.M)


def _paginas() -> list[tuple[str, str]]:
    """(id, seção) na ordem do menu, lidos de PAGINAS em nucleo/estado.js."""
    return _PAGINA.findall((WEB / "js" / "nucleo" / "estado.js").read_text(encoding="utf-8"))


def test_menu_poe_variaveis_no_fim_como_avancado():
    paginas = _paginas()
    assert paginas[-1] == ("variaveis", "AVANÇADO")
    analise = [i for i, s in paginas if s == "ANÁLISE"]
    assert "variaveis" not in analise
    assert analise[1:4] == ["visao-geral", "mapa", "perfil"]


def test_autores_no_menu_depois_de_sobre_os_dados():
    paginas = _paginas()
    assert paginas[paginas.index(("sobre", "GESTÃO")) + 1] == ("sobre-os-autores", "GESTÃO")


def test_variaveis_continua_com_montador():
    roteador = (WEB / "js" / "roteador.js").read_text(encoding="utf-8")
    assert '"variaveis": variaveis.montar' in roteador


def test_perfil_aponta_para_outras_variaveis():
    perfil = (WEB / "js" / "paginas" / "perfil.js").read_text(encoding="utf-8")
    assert 'href="#/variaveis"' in perfil


def test_qualidade_no_menu_depois_do_perfil():
    ids = [i for i, _ in _paginas()]
    assert ("qualidade", "ANÁLISE") in _paginas()
    assert ids.index("qualidade") == ids.index("perfil") + 1


def test_qualidade_tem_montador():
    roteador = (WEB / "js" / "roteador.js").read_text(encoding="utf-8")
    assert '"qualidade": qualidade.montar' in roteador


def test_qualidade_explica_base_e_referencia():
    tela = (WEB / "js" / "paginas" / "qualidade.js").read_text(encoding="utf-8")
    for texto in ("fichas avaliáveis", "sem data de encerramento registrada",
                  "referência provisória", "dados disponíveis até"):
        assert texto in tela


def test_sobre_explica_os_prazos():
    sobre = (WEB / "js" / "paginas" / "sobre.js").read_text(encoding="utf-8")
    for texto in ("60 dias", "Digitação", "sem data de encerramento registrada", "referência provisória"):
        assert texto in sobre


def test_mapa_tem_incidencia_suavizada():
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert 'data-medida="incidencia_suavizada"' in mapa
    assert '"incidencia_suavizada"' in mapa.split("function tabelaMunicipios")[1]  # coluna da tabela
    assert "Number.isFinite" in mapa.split("function desenharMapa")[1]  # escala só com números
    sobre = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    assert "Incidência suavizada" in sobre
    assert ("A incidência também não aparece na contagem pelo município de notificação, "
            "porque a população não corresponde aos casos.") in sobre
    assert "divide pela população do mesmo sexo e faixa etária" in sobre  # N26


def test_painel_lateral_mostra_incidencia_suavizada():
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    lateral = mapa.split("function desenharLateral")[1].split("function tabelaMunicipios")[0]
    assert "incidencia_suavizada" in lateral and "Incidência suavizada" in lateral
    assert "inc != null" in lateral  # sem município, o bloco da área some quando o topo não tem incidência


def test_visao_explica_curva_oculta():
    t = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    assert "contagens_ocultas" in t and "proteger a privacidade" in t


def test_visao_explica_mes_oculto():
    t = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    assert "casos por mês de um município" in t and "d.mes" in t


def test_visao_explica_falta_de_faixa_e_de_dados():
    v = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    for texto in ("são precisos pelo menos 5 anos anteriores completos baixados",
                  "sobraram menos de 5 anos", "Nenhum caso registrado em", "não baixados para esta área"):
        assert texto in v


def test_sobre_explica_canal_endemico():
    t = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    assert "Faixa histórica" in t and "1,5 vez a mediana" in t and "5 anos" in t and "provisório" in t and "1 em cada 4 anos" in t


def test_curva_semanal_tem_caixa_de_anos_anteriores():
    v = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    s = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    assert "Mostrar anos anteriores" in v and 'type="checkbox"' in v
    assert "Mostrar anos anteriores" in s


def test_mapa_colore_por_faixas():
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    desenho = mapa.split("function desenharMapa")[1].split("function ligarInteracao")[0]
    assert 'from "../nucleo/faixas.js"' in mapa
    assert "faixas(valores)" in desenho and "classe(" in desenho and "tom(" in desenho
    assert "linear-gradient" not in desenho and "vmax" not in desenho  # sem a rampa contínua
    assert "escala-faixa" in desenho and "} a ${" in desenho  # linha "X a Y" de cada faixa
    assert "menos de " in desenho  # faixa que arredonda para zero não parece o zero
    assert 'matchMedia("(max-width: 900px)")' in desenho  # sem espaço reservado à direita no celular


def test_legenda_do_mapa_vai_para_baixo_no_celular():
    t = (WEB / "css/paginas/mapa.css").read_text(encoding="utf-8")
    celular = re.search(r"@media \(max-width: 900px\)\s*\{(.*?)(?=@media|\Z)", t, re.S).group(1)
    assert ".mapa-area:has(.escala)" in celular and ".mapa-area .escala {" in celular
    assert ":has(.escala-alerta)" not in celular and ".mapa-area .escala-alerta" not in celular  # vale para as duas legendas
    assert ".escala-barra" not in t and ".escala-ticks" not in t


def test_sobre_explica_as_cores_do_mapa():
    t = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    assert "Cores do mapa" in t and "5 faixas" in t and "mesmo número de municípios" in t
    assert "o menor e o maior valor de cada faixa" in t


def test_tabela_no_celular_mostra_so_municipio_e_medida():
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    tabela = mapa.split("function tabelaMunicipios")[1]
    assert "so-largo" in tabela and "estado.medida" in tabela and "return desenhar" in tabela
    assert "escolhida" in tabela  # ordem escolhida pela pessoa não é trocada pela medida
    assert "estreito.matches" in tabela  # no celular, sem ordem escolhida, a tabela segue a medida visível
    assert "redesenharTabela()" in mapa.split("export async function montar")[1].split("function marcarMedida")[0]
    css = (WEB / "css/paginas/mapa.css").read_text(encoding="utf-8")
    assert ".so-largo { display: none; }" in css.split("@media (max-width: 520px)")[1]
    # texto longo (alerta, nomes de município) quebra linha em vez de forçar rolagem
    assert "#tab-mun th, #tab-mun td { white-space: normal;" in css.split("@media screen {")[1]


def test_mapa_e_tabela_redesenham_ao_girar_a_tela():
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    montar = mapa.split("export async function montar")[1].split("function marcarMedida")[0]
    assert 'addEventListener("change"' in montar and 'removeEventListener("change"' in montar
    assert "pedido !== estado.pedido" in montar.split('addEventListener("change"')[0]  # ao sair da tela, solta o ouvinte


def test_mapa_pode_colorir_por_alerta():
    t = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert 'data-medida="alerta"' in t and "--alerta-acima" in t and "Última semana epidemiológica considerada" in t
    tema = (WEB / "css/base/tema.css").read_text(encoding="utf-8")
    assert tema.count("--alerta-acima:") == 2


def test_aviso_de_faixa_zero_so_vale_para_acima():
    t = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert 'm.alerta === "acima" && m.faixa_zero' in t and "PESO[r.alerta]" in t


def test_esperado_ate_com_uma_casa_e_motivos_do_alerta():
    t = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert "fmt(r.esperado_ate, 1)" in t and "fmt(r.esperado_ate)" not in t
    assert "Alerta da semana indisponível" in t
    assert "Semana ainda não baixada para esta UF" in (WEB / "js/nucleo/historico.js").read_text(encoding="utf-8")
    assert "alerta_ano_referencia" in t and "Inclua o ano mais recente" not in t


def test_tabela_comeca_pelo_alerta():
    t = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8").split("function tabelaMunicipios")[1]
    assert 'estado.porRegional ? estado.medida : sem ? "alerta" : "casos"' in t  # por município, com alerta, começa por ele
    assert "casos_semana" not in t.split(".sort(")[1].split("});")[0]  # D7: a ordem não revela a contagem da semana


def test_consultar_recarrega_os_avisos():
    t = (WEB / "js/paginas/atualizar.js").read_text(encoding="utf-8")
    trecho = t.split('$("#consultar").onclick')[1].split("};")[0]
    assert trecho.index('postJSON("/api/dados/listar")') < trecho.index("await recarregarMeta()") < trecho.index("desenhar()")


def test_atencao_e_a_primeira_da_analise():
    assert [i for i, s in _paginas() if s == "ANÁLISE"][0] == "atencao"


def test_atencao_tem_montador():
    assert '"atencao": atencao.montar' in (WEB / "js/roteador.js").read_text(encoding="utf-8")


def test_atencao_separa_falta_de_informacao():
    t = (WEB / "js/paginas/atencao.js").read_text(encoding="utf-8")
    for txt in ("MOTIVOS[i.motivo_historico]", "Sem dados do período", "Não foi possível calcular",
                "Nenhum caso na semana", "não se aplica", "Última semana epidemiológica considerada",
                "proteger a privacidade", "não a declaração de uma epidemia"):
        assert txt in t


def test_sobre_pendencias_nao_usa_data_de_encerramento():
    t = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    trecho = t.split("Fichas em aberto há mais de 60 dias", 1)[1].split("</dd>", 1)[0]
    assert "sem data de encerramento" not in trecho
    assert "A data de encerramento não é usada" in trecho


def _atencao_js():
    return (WEB / "js/paginas/atencao.js").read_text(encoding="utf-8")


def test_atencao_erro_de_pedido_antigo_nao_escreve():
    trecho = _atencao_js().split("catch", 1)[1].split("erroHtml", 1)[0]
    assert "estado.pedido" in trecho


def test_atencao_nao_se_aplica_so_com_calculo():
    trecho = _atencao_js().split("function pendencias", 1)[1].split("function linha", 1)[0]
    for txt in ("sem_dados_periodo", '"erro"', "i.estado"):
        assert txt in trecho


def test_atencao_total_do_item_nao_depende_de_contagens_ocultas():
    linha = next(x for x in _atencao_js().splitlines() if x.strip().startswith("const num ="))
    assert "i.casos" in linha
    assert "contagens_ocultas" not in linha


def test_periodo_padrao_e_dos_ultimos_anos():
    js = (WEB / "js" / "nucleo" / "filtros.js").read_text(encoding="utf-8")
    assert "ANOS_PADRAO" in js
    assert "f.ini = anos[0]" not in js  # a tela não pode voltar a começar no primeiro ano baixado


def test_endereco_leva_os_filtros():
    nav = (WEB / "js/nucleo/navegacao.js").read_text(encoding="utf-8")
    rot = (WEB / "js/roteador.js").read_text(encoding="utf-8")
    main = (WEB / "js/main.js").read_text(encoding="utf-8")
    assert "lerLink(location.hash).pagina" in nav
    assert "history.replaceState" in rot and "montarLink(id" in rot
    assert "lerLink(location.hash).filtros" in main
    inicio = main.index("async function iniciar")
    assert inicio < main.index("aplicarLink()", inicio) < main.index("await recarregarMeta()")
    assert "aplicarLink()" in main[main.index('"hashchange"'):][:400]  # também no link colado na mesma aba


def test_normalizar_descarta_faixa_desconhecida():
    fil = (WEB / "js/nucleo/filtros.js").read_text(encoding="utf-8")
    assert "f.faixa = f.faixa.filter" in fil and "m.faixas.includes" in fil


def test_cabecalho_tem_copiar_link():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    assert 'id="copiar-link"' in cab and "Copiar link" in cab and "Link copiado" in cab
    assert 'aria-live="polite"' in cab and "painel instalado" in cab


def test_copiar_link_tem_alternativa():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    assert "navigator.clipboard" in cab and "window.prompt" in cab


def test_menu_leva_os_filtros_no_link():
    # clicar na tela atual não muda o endereço (antes reabria a tela e perdia o município clicado no mapa)
    rot = (WEB / "js/roteador.js").read_text(encoding="utf-8")
    menu = rot[rot.index("export function montarMenu"):rot.index("export async function render")]
    assert 'href="${montarLink(id' in menu and 'href="#/${id}"' not in menu


# ---------------------------------------------------------------- exportação, imagem e impressão (N22)


def test_ficha_completa_baixa_direto():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    assert '"csv_completo"' in cab and "window.location" in cab  # arquivo grande não passa pela memória


def test_cabecalho_tem_area_de_aviso():
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    assert 'class="aviso-exportar" role="alert"' in cab


def test_todo_baixar_passa_o_botao():
    # sem botão, não há onde mostrar o aviso
    cab = (WEB / "js/componentes/cabecalho.js").read_text(encoding="utf-8")
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert '$("#exportar-btn", raiz) : b)' in cab and ', $("#exp-mun"))' in mapa


def test_graficos_tem_botao_de_imagem():
    visao = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    perfil = (WEB / "js/paginas/perfil.js").read_text(encoding="utf-8")
    for g in ("g-semana", "g-ano", "g-mes"):
        assert f'botaoImagem("{g}")' in visao, g
    assert 'botaoImagem("g-pir")' in perfil


def test_botao_imagem_so_aparece_depois_de_desenhar():
    graf = (WEB / "js/componentes/graficos.js").read_text(encoding="utf-8")
    trecho = graf[graf.index("export function plot"):graf.index("export function limparGraficos")]
    assert "el._desenho = Plotly.react" in trecho and "return el._desenho" in trecho
    assert ".then(" in trecho and 'removeAttribute("hidden")' in trecho
    botao = graf[graf.index("export const botaoImagem"):]
    assert re.search(r"<button[^>]*data-imagem[^>]* hidden", botao)  # nasce escondido
    # sem esta regra, um display: da classe do botão venceria o atributo hidden
    assert "[hidden] { display: none !important; }" in (WEB / "css/base/base.css").read_text(encoding="utf-8")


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
    for parte in ("termo()", "residência", "notificação", "Sexo:", "Faixa etária:", "SEXOS"):
        assert parte in trecho, parte


def test_curva_semanal_nomeia_faixa_e_mediana():
    visao = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    assert 'name: "Faixa histórica"' in visao and 'name: "Mediana"' in visao


def test_um_unico_ouvinte_de_imagem():
    main = (WEB / "js/main.js").read_text(encoding="utf-8")
    assert "[data-imagem]" in main and "salvarImagem" in main


def test_impressao_importada_por_ultimo():
    linhas = [li for li in (WEB / "css/main.css").read_text(encoding="utf-8").splitlines() if li.startswith("@import")]
    assert linhas[-1] == '@import url("impressao.css");'


def test_impressao_esconde_o_que_nao_e_conteudo():
    css = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    assert "@media print" in css and "@page" in css and "html.imprimindo" in css
    for sel in (".sidebar", ".menu-abrir", ".cabecalho-acoes", ".filtros", ".tooltip", "[data-imagem]", ".tabela-grafico > summary",
                ".btn", ".zoom", ".busca", ".alerta .fechar"):
        assert sel in css, sel
    assert "print-color-adjust: exact" in css


def test_impressao_nao_prende_tabelas_longas():
    css = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    assert ".card:has(.js-plotly-plot)" in css and "break-inside: avoid" in css
    assert "thead { display: table-header-group; }" in css and "tr { break-inside: avoid; }" in css
    assert not re.search(r"(^|[\s,])\.card\s*\{[^}]*break-inside:\s*avoid", css)  # cartão genérico pode quebrar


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


def test_redesenhar_espera_os_graficos():
    graf = (WEB / "js/componentes/graficos.js").read_text(encoding="utf-8")
    assert "el._desenho = " in graf
    trecho = graf[graf.index("export async function redesenhar"):]
    assert "await Promise.all(graficos.map((g) => g._desenho))" in trecho
    assert "Plotly.Plots.resize" in graf


def test_impressao_prepara_antes_de_imprimir():
    imp = (WEB / "js/componentes/impressao.js").read_text(encoding="utf-8")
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


def test_impressao_tabelas_cabem_na_folha():
    # tabela larga (tela Dados, 12 colunas) não pode ficar cortada à direita no PDF
    css = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    impressao = css.split("@media print", 1)[1]
    assert re.search(r"\.tabela-wrap\s*\{[^}]*overflow:\s*visible", impressao)
    assert re.search(r"th,\s*td\s*\{[^}]*white-space:\s*normal", impressao)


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


def test_titulos_da_tabela_ordenam_pelo_teclado():
    tabela = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8").split("function tabelaMunicipios")[1]
    assert '<button type="button" class="botao-ord"' in tabela
    assert '"none"' not in tabela  # aria-sort só na coluna ordenada
    assert 'aria-hidden="true"' in tabela  # a seta não é lida, quem informa é o aria-sort
    assert ".focus()" in tabela  # o foco volta ao título depois de redesenhar
    assert '<caption class="so-leitor">' in tabela  # avisa que os títulos ordenam
    assert 'aria-live="polite"' in tabela and "em ordem" in tabela
    css = (WEB / "css/componentes/tabelas.css").read_text(encoding="utf-8")
    assert ".botao-ord" in css
    assert ".so-leitor" in (WEB / "css/base/base.css").read_text(encoding="utf-8")
    assert "botao-ord" not in (WEB / "css/impressao.css").read_text(encoding="utf-8")  # título continua impresso


def test_trocar_de_tela_fecha_a_dica():
    # o elemento com foco some no innerHTML sem garantia de focusout: a dica ficaria aberta na tela nova
    rot = (WEB / "js/roteador.js").read_text(encoding="utf-8")
    assert "reiniciarDica();" in rot.split("limparGraficos();")[1].split("raiz.innerHTML")[0]


def test_municipio_escolhido_sem_mouse():
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert '<select id="sel-mun"' in mapa and 'for="sel-mun"' in mapa and "Ver detalhes do município" in mapa
    assert mapa.count("selecionarMunicipio(") >= 3  # definição + clique no mapa + lista
    sel = mapa.split("function selecionarMunicipio")[1].split("\nfunction ")[0]
    assert "estado.f" not in sel and "desenhar()" not in sel and "desenharMapa" not in sel
    assert "tabela" in mapa.split('role="img"')[1].split(">")[0]  # a descrição do mapa aponta para a tabela
    lista = mapa.split("function listaMunicipios")[1].split("\nfunction ")[0]
    assert "cod6.localeCompare" in lista  # desempate: há nomes repetidos entre UFs
    assert "escolha-mun" in (WEB / "css/impressao.css").read_text(encoding="utf-8")


def test_cada_grafico_tem_ver_em_tabela():
    graf = (WEB / "js/componentes/graficos.js").read_text(encoding="utf-8")
    trecho = graf[graf.index("export function plot"):graf.index("export async function salvarImagem")]
    for t in ("dadosDaTabela", "<details", "Ver em tabela", "<caption", 'scope="col"', 'scope="row"',
              '"role", "img"', '"afterend"', "esc(s.nome)", "`. ${traco}`"):
        assert t in trecho, t  # tabela é irmã do gráfico, fora do role="img"
    assert "tabela = " not in trecho  # toda chamada diz o nome da primeira coluna
    for arq in ("visao.js", "perfil.js"):
        js = (WEB / "js/paginas" / arq).read_text(encoding="utf-8")
        assert js.count("plot($(") == js.count("categoria:"), arq
    visao = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    assert visao.count("name: t") == 2  # ano e mês entram na tabela
    assert "limites: encerradas" in visao  # semanas sem casos não viram "sem dado"; o servidor diz até onde


def test_impressao_mostra_tabela_aberta_e_esconde_o_botao():
    css = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    assert css.count(".tabela-grafico > summary") == 2
    assert not re.search(r"\.tabela-grafico\s*[,{]", css)  # o details inteiro nunca é escondido
    assert ":not(:has(details[open]))" in css  # cartão com tabela longa pode quebrar a página
    assert ".js-plotly-plot { break-inside: avoid; }" in css  # o gráfico em si não se parte
    assert ".tabela-grafico .tabela-wrap { max-height: none; }" in css  # sem corte no papel


def test_link_para_pular_o_menu():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    assert html.index('class="pular"') < html.index('id="sidebar"')
    assert 'href="#pagina"' in html and '<div id="pagina" tabindex="-1"></div>' in html  # pula também o botão do menu
    main = (WEB / "js/main.js").read_text(encoding="utf-8")
    linha = main.split('$(".pular")')[1].split("\n")[0]
    assert "preventDefault" in linha and '"#pagina"' in linha and "focus()" in linha  # sem troca de tela
    css = (WEB / "css/base/estrutura.css").read_text(encoding="utf-8")
    assert ".pular" in css and not re.search(r"outline:\s*(none|0)", css)
    imp = (WEB / "css/impressao.css").read_text(encoding="utf-8")
    assert imp.count(".pular") == 2


def test_aria_label_so_com_papel():
    # aria-label em <span>/<div> sem role é proibido (o Lighthouse reprova): o ícone "i" é imagem, a variação é nota
    kpis = (WEB / "js/componentes/kpis.js").read_text(encoding="utf-8")
    assert '<span class="info" role="img"' in kpis and '<div class="kpi-var" role="note"' in kpis
    filtros = (WEB / "js/componentes/filtros.js").read_text(encoding="utf-8")
    assert '<span class="badge" aria-label' not in filtros and 'class="so-leitor">${extras} filtro' in filtros


def test_obitos_em_investigacao_no_quadro_e_no_sobre():
    kpis = (WEB / "js/componentes/kpis.js").read_text(encoding="utf-8")
    assert "obitos_investigacao" in kpis and "em investigação" in kpis
    sobre = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    assert "<dt>Óbito em investigação</dt>" in sobre


def test_anos_da_populacao_por_sexo_vem_do_servidor():
    # fixos no JS, ficariam errados quando o arquivo de população for atualizado
    for arq in ("js/componentes/kpis.js", "js/paginas/sobre.js"):
        texto = (WEB / arq).read_text(encoding="utf-8")
        assert "2015" not in texto and "anos_populacao_sexo_idade" in texto, arq


def test_clique_filtra_so_categorias_que_sao_filtros():
    # N21: só faixa etária (pirâmide), ano e município filtram; raça/cor não é filtro do painel
    perfil = (WEB / "js/paginas/perfil.js").read_text(encoding="utf-8")
    visao = (WEB / "js/paginas/visao.js").read_text(encoding="utf-8")
    graf = (WEB / "js/componentes/graficos.js").read_text(encoding="utf-8")
    barras = (WEB / "js/componentes/barras.js").read_text(encoding="utf-8")
    mapa = (WEB / "js/paginas/mapa.js").read_text(encoding="utf-8")
    assert "filtrar:" in perfil and "faixa: [" in perfil
    assert "filtrar:" in visao and "ini: +" in visao
    assert "filtrarPeloGrafico({ mun: [cod], reg: \"\" }" in mapa
    assert "button" not in barras  # quadros do perfil (raça/cor, evolução...) não filtram
    assert graf.count('"plotly_click"') == 1 and "el._clique" in graf  # um ouvinte só, mesmo ao redesenhar pelo tema


def test_quadro_diz_a_base_dos_obitos_em_investigacao():
    # o quadro conta as não descartadas (prováveis); o gráfico Evolução segue a contagem escolhida
    kpis = (WEB / "js/componentes/kpis.js").read_text(encoding="utf-8")
    assert "em investigação entre os prováveis`" in kpis


def test_sobre_avisa_que_a_populacao_por_sexo_difere_bastante_ate_2021():
    # até 2021 centenas de municípios diferem mais de 20% da população do IBGE; de 2022 em diante, quase nada
    sobre = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    assert "difere um pouco" not in sobre
    assert "Até 2021" in sobre and "mais de 20%" in sobre


def test_sobre_explica_a_curva_no_comeco_e_no_fim_do_ano():
    t = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    item = t.split("<dt>Curva por semana no começo e no fim do ano</dt>")[1].split("</dd>")[0]
    assert "arquivo do ano seguinte" in item and "dois ou mais anos depois ficam fora das duas" in item
    assert "a soma da curva pode ser diferente do total de casos" in item


def test_periodo_inicial_e_o_mesmo_na_tela_na_api_e_nos_textos():
    # mudar só um dos lados faria a tela e a API abrirem em períodos diferentes
    from sinan.api.filtros import ANOS_PADRAO

    js = (WEB / "js/nucleo/filtros.js").read_text(encoding="utf-8")
    assert re.findall(r"^const ANOS_PADRAO = (\d+);", js, re.M) == [str(ANOS_PADRAO)]
    atalhos = (WEB / "js/componentes/filtros.js").read_text(encoding="utf-8")
    assert f'data-anos="{ANOS_PADRAO}">Últimos {ANOS_PADRAO} anos</button>' in atalhos
    sobre = (WEB / "js/paginas/sobre.js").read_text(encoding="utf-8")
    assert f"abre nos últimos {ANOS_PADRAO} anos" in sobre.split("<dt>Período inicial</dt>")[1].split("</dd>")[0]
