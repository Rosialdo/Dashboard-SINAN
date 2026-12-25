"""Tela "Tabulação cruzada" (N19, ISSUE #48), no navegador de verdade: Playwright com o Chrome instalado.

Reaproveita o servidor e o navegador de test_primeira_tela.py (sem Chrome, pula; com CI definida, falha).
"""

import pytest
from test_primeira_tela import CELULAR, NOTEBOOK, endereco, navegador, sem_rolagem_lateral  # noqa: F401 (fixtures)

PRONTA = "() => document.querySelector('#tab-cruzada table')"


@pytest.fixture
def abrir(navegador, endereco):  # noqa: F811
    contextos = []

    def _abrir(tamanho=NOTEBOOK):
        ctx = navegador.new_context(viewport=tamanho)
        contextos.append(ctx)
        pg = ctx.new_page()
        pg.goto(f"{endereco}/#/tabulacao")
        pg.wait_for_function(PRONTA, timeout=20000)
        return pg

    yield _abrir
    for c in contextos:
        c.close()


def escolher(pg, sel, valor):
    with pg.expect_response(lambda r: "/api/tabulacao?" in r.url) as resp:
        pg.select_option(sel, valor)
    pg.wait_for_function("() => !document.querySelector('#tab-cruzada .esqueleto')")
    return resp.value


def numero(texto):
    return int(texto.replace(".", ""))


def test_tabela_com_totais_e_cabecalhos(abrir):  # noqa: F811
    pg = abrir()
    assert pg.locator('.nav-item[aria-current="page"]').inner_text() == "Tabulação cruzada"
    d = escolher(pg, "#tab-linha", "mun").json()
    linhas = pg.locator("#tab-cruzada tbody tr")
    assert linhas.count() == len(d["linhas"]) + 1  # mais a de total
    assert linhas.last.locator("th").inner_text() == "Total"
    assert numero(linhas.last.locator("td").last.inner_text()) == d["total"]
    # leitor de tela: legenda e cabeçalhos ligados às células
    assert "Município de residência" in pg.locator("#tab-cruzada caption").text_content()
    assert pg.locator('#tab-cruzada thead th[scope="col"]').count() == len(d["colunas"]) + 2
    assert pg.locator('#tab-cruzada tbody th[scope="row"]').count() == len(d["linhas"]) + 1
    assert f"{d['total']:,}".replace(",", ".") in pg.inner_text("#tab-resumo")


def test_mesma_variavel_troca_linhas_e_colunas(abrir):  # noqa: F811
    pg = abrir()
    linha, coluna = pg.input_value("#tab-linha"), pg.input_value("#tab-coluna")
    r = escolher(pg, "#tab-linha", coluna)
    assert r.status == 200
    assert (pg.input_value("#tab-linha"), pg.input_value("#tab-coluna")) == (coluna, linha)


def test_teclado_escolhe_e_rola_a_tabela(abrir):  # noqa: F811
    pg = abrir()
    pg.focus("#tab-linha")
    pg.keyboard.press("Tab")
    assert pg.evaluate("document.activeElement.id") == "tab-coluna"
    pg.keyboard.press("Tab")
    assert pg.evaluate("document.activeElement.id") == "tab-exportar"
    pg.keyboard.press("Tab")
    area = pg.evaluate("((e) => [e.className, e.getAttribute('role'), !!e.ariaLabel])(document.activeElement)")
    assert area == ["tabela-wrap", "region", True]


def test_escolha_continua_ao_mudar_o_filtro(abrir):  # noqa: F811
    pg = abrir()
    escolher(pg, "#tab-linha", "mun")
    with pg.expect_response(lambda r: "/api/tabulacao?" in r.url and "sexo=Feminino" in r.url) as resp:
        pg.evaluate('import("/static/js/nucleo/filtros.js").then((f) => f.mudarFiltro({ sexo: ["Feminino"] }))')
    assert "linha=mun" in resp.value.url
    pg.wait_for_selector("#tab-linha option:checked", state="attached")
    assert pg.input_value("#tab-linha") == "mun"


def test_resposta_atrasada_nao_troca_a_tabela(abrir):  # noqa: F811
    pg = abrir()
    presos = []
    pg.route("**/api/tabulacao?*linha=mun*", lambda rota: presos.append(rota))
    with pg.expect_request(lambda r: "linha=mun" in r.url):
        pg.select_option("#tab-linha", "mun")
    outra = pg.locator("#tab-linha optgroup:nth-of-type(2) option").first
    escolher(pg, "#tab-linha", outra.get_attribute("value"))
    pg.wait_for_function(PRONTA)
    antes = pg.inner_html("#tab-cruzada")
    with pg.expect_response(lambda r: "linha=mun" in r.url):
        presos[0].continue_()
    pg.wait_for_timeout(300)
    assert pg.inner_html("#tab-cruzada") == antes


def test_trocar_de_doenca_volta_ao_padrao(abrir):  # noqa: F811
    # o número da variável é a posição na lista de cada doença: em outra, seria outra variável
    pg = abrir()
    numero_ = pg.locator("#tab-linha optgroup:nth-of-type(2) option").first.get_attribute("value")
    escolher(pg, "#tab-linha", numero_)
    pg.route("**/api/variaveis?*", lambda r: r.fulfill(json=[]))
    pg.route("**/api/tabulacao?*", lambda r: r.fulfill(status=400, json={"erro": "x"}))
    with pg.expect_request(lambda r: "/api/tabulacao?" in r.url) as pedido:
        pg.evaluate("""Promise.all([import("/static/js/nucleo/estado.js"), import("/static/js/nucleo/filtros.js")]).then(([e, f]) => {
          e.estado.meta.agravos.push({ ...e.estado.meta.agravos[0], codigo: "DENG", nome: "Dengue" });
          f.mudarFiltro({ agravo: "DENG" }); })""")
    assert "linha=semana&coluna=faixa" in pedido.value.url


def test_tabela_grande_demais_mostra_a_mensagem(abrir, monkeypatch):  # noqa: F811
    from sinan.api.rotas import tabulacao

    pg = abrir()
    monkeypatch.setattr(tabulacao, "LIMITE_CELULAS", 1)
    assert escolher(pg, "#tab-linha", "mun").status == 400
    assert "grande demais" in pg.inner_text("#tab-cruzada [role=alert]")
    assert not pg.is_visible("#tab-exportar") and pg.inner_text("#tab-resumo") == ""


def test_exportar_baixa_o_csv(abrir):  # noqa: F811
    pg = abrir()
    with pg.expect_download() as baixado:
        pg.click("#tab-exportar")
    assert baixado.value.suggested_filename == "sinan_ACBI_2006-2006_tabulacao.csv"


def test_celular_rola_so_a_tabela(abrir):  # noqa: F811
    pg = abrir(CELULAR)
    escolher(pg, "#tab-linha", "mun")
    assert sem_rolagem_lateral(pg)
    pg.evaluate("document.querySelector('#tab-cruzada .tabela-wrap').scrollLeft = 200")
    caixa, th = (pg.locator(s).first.bounding_box() for s in ("#tab-cruzada .tabela-wrap", "#tab-cruzada tbody th"))
    assert abs(th["x"] - caixa["x"]) <= 2  # o nome da linha fica à vista


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR], ids=["notebook", "celular"])
def test_nome_das_colunas_fica_a_vista_ao_rolar(abrir, tamanho):  # noqa: F811
    pg = abrir(tamanho)
    escolher(pg, "#tab-linha", "mun")
    escolher(pg, "#tab-coluna", "semana")
    pg.evaluate("document.querySelector('#tab-cruzada .tabela-wrap').scrollLeft = 600")
    pg.wait_for_timeout(100)
    caixa, nome, primeira = (pg.locator(s).first.bounding_box() for s in (
        "#tab-cruzada .tabela-wrap", "#tab-cruzada .nome-colunas", "#tab-cruzada thead th"))
    assert pg.evaluate("document.querySelector('#tab-cruzada .tabela-wrap').scrollLeft") > 300
    assert nome["x"] >= primeira["x"] + primeira["width"]  # ao lado da primeira coluna, não atrás dela
    assert nome["x"] + nome["width"] <= caixa["x"] + caixa["width"]


def test_publicado_sem_menu_e_sem_link(navegador, endereco):  # noqa: F811
    from sinan.api import app

    ctx = navegador.new_context(viewport=NOTEBOOK)
    pg = ctx.new_page()
    app.state.publico = True
    try:
        pg.goto(f"{endereco}/#/tabulacao")
        pg.wait_for_function("location.hash.startsWith('#/visao-geral')")
        pg.wait_for_selector("#nav .nav-item")
        assert "Tabulação cruzada" not in pg.inner_text("#nav")
        assert pg.locator("#tab-cruzada").count() == 0
        pg.evaluate("location.hash = '#/sobre'")
        pg.wait_for_function("document.querySelector('h1').textContent === 'Sobre os dados'")
        assert "Tabulação cruzada" not in pg.inner_text("#pagina")
    finally:
        app.state.publico = False
        ctx.close()


def test_sobre_explica_a_tabulacao(navegador, endereco):  # noqa: F811
    ctx = navegador.new_context()
    pg = ctx.new_page()
    pg.goto(f"{endereco}/#/sobre")
    pg.wait_for_selector("#pagina .rodape")
    assert "Tabulação cruzada" in pg.inner_text("#pagina dl")
    ctx.close()
