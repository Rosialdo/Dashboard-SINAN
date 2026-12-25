"""Primeira tela compacta (N15), no navegador de verdade: Playwright com o Chrome instalado.

Sem Chrome, os testes são pulados; na integração contínua (CI definida), falham, para a
tela não ficar sem conferência.
"""

from __future__ import annotations

import json
import os
import socket
import threading
import time
from urllib.parse import parse_qs, urlparse

import pytest

sync_api = pytest.importorskip("playwright.sync_api")

NOTEBOOK = {"width": 1366, "height": 650}  # área útil de uma tela 1366×768, sem abas e barra do navegador
CELULAR = {"width": 390, "height": 844 - 94}
COMPUTADOR = {"width": 1920, "height": 1080}


@pytest.fixture(scope="module")
def endereco(dados_teste):
    import uvicorn

    from sinan.api import app

    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))  # o Uvicorn recebe o socket já reservado: nenhum outro processo toma a porta
    porta = sock.getsockname()[1]
    servidor = uvicorn.Server(uvicorn.Config(app, log_level="warning"))
    t = threading.Thread(target=servidor.run, kwargs={"sockets": [sock]}, daemon=True)
    t.start()
    prazo = time.monotonic() + 15
    while not servidor.started:
        if not t.is_alive() or time.monotonic() > prazo:
            sock.close()
            pytest.fail("o servidor de teste não subiu em 15 s")
        time.sleep(0.05)
    yield f"http://127.0.0.1:{porta}"
    servidor.should_exit = True
    t.join(5)
    sock.close()


@pytest.fixture(scope="module")
def navegador():
    with sync_api.sync_playwright() as p:
        try:  # no Windows o Chrome não costuma estar no PATH: o próprio Playwright o encontra
            nav = p.chromium.launch(channel="chrome")
        except sync_api.Error as e:
            if os.environ.get("CI"):
                raise
            pytest.skip(f"Chrome não encontrado: {e.message.splitlines()[0]}")
        yield nav
        nav.close()


@pytest.fixture
def abrir(navegador, endereco):
    """Abre uma tela com o tamanho dado e espera os indicadores (e a curva, na visão geral)."""
    paginas = []

    def _abrir(tela="visao-geral", tamanho=CELULAR, tema="claro"):
        ctx = navegador.new_context(viewport=tamanho)
        pg = ctx.new_page()
        pg.goto(f"{endereco}/?tema={'dark' if tema == 'escuro' else 'light'}#/{tela}")
        pg.wait_for_selector("#kpis .kpi, #kpis .erro", timeout=20000)
        if tela == "visao-geral":
            pg.wait_for_selector("#g-semana .main-svg", timeout=20000)
        paginas.append(ctx)
        return pg

    yield _abrir
    for c in paginas:
        c.close()


def area_do_grafico_visivel(pg) -> float:
    """Altura (px) da área de plotagem da curva semanal que aparece sem rolar a tela."""
    return pg.evaluate("""() => {
      const r = document.querySelector('#g-semana .nsewdrag').getBoundingClientRect();
      return Math.max(0, Math.min(r.bottom, innerHeight) - Math.max(r.top, 0));
    }""")


def sem_rolagem_lateral(pg) -> bool:
    return pg.evaluate("document.documentElement.scrollWidth <= innerWidth")


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR, COMPUTADOR], ids=["notebook", "celular", "computador"])
@pytest.mark.parametrize("tema", ["claro", "escuro"])
def test_curva_aparece_na_primeira_tela(abrir, tamanho, tema):
    pg = abrir(tamanho=tamanho, tema=tema)
    assert pg.evaluate("document.documentElement.dataset.theme") == ("dark" if tema == "escuro" else "light")
    assert pg.evaluate("scrollY") == 0
    assert sem_rolagem_lateral(pg)
    area = area_do_grafico_visivel(pg)
    if tamanho is CELULAR and area < 120:
        # o cabeçalho (título, recorte e três botões) e os seis indicadores em três linhas ainda deixam
        # a curva abaixo da primeira tela; a decisão 10 do roadmap pede no celular só "não quebrar"
        pytest.xfail("curva abaixo da primeira tela no celular")
    assert area >= 120


# ------------------------------------------------------------ filtros recolhíveis no celular

def painel_aberto(pg) -> bool:
    return pg.is_visible("#filtros-campos #f-agravo")


def test_filtros_comecam_recolhidos_no_celular(abrir):
    pg = abrir()
    botao = pg.locator(".filtros-resumo")
    assert botao.get_attribute("type") == "button"
    assert botao.get_attribute("aria-expanded") == "false"
    assert botao.get_attribute("aria-controls") == "filtros-campos"
    assert pg.locator("#filtros-campos").count() == 1
    assert not painel_aberto(pg)


def test_botao_abre_e_fecha_e_aria_acompanha(abrir):
    pg = abrir()
    botao = pg.locator(".filtros-resumo")
    botao.click()
    assert painel_aberto(pg) and botao.get_attribute("aria-expanded") == "true"
    botao.click()
    assert not painel_aberto(pg) and botao.get_attribute("aria-expanded") == "false"


def test_teclado_abre_o_painel(abrir):
    pg = abrir()
    pg.focus(".filtros-resumo")
    pg.keyboard.press("Enter")
    assert painel_aberto(pg)
    pg.keyboard.press("Space")
    assert not painel_aberto(pg)


def test_trocar_filtro_mantem_painel_aberto_e_foco(abrir):
    pg = abrir()
    pg.click(".filtros-resumo")
    pg.focus("#f-mun")
    antigo = pg.query_selector("#f-mun")
    valor = pg.locator("#f-mun option").nth(1).get_attribute("value")
    pg.select_option("#f-mun", valor)
    pg.wait_for_function("el => !el.isConnected", arg=antigo)  # a tela foi redesenhada
    assert pg.eval_on_selector("#f-mun", "el => el.value") == valor
    assert painel_aberto(pg)
    assert pg.evaluate("document.activeElement.id") == "f-mun"
    assert pg.get_attribute(".filtros-resumo", "aria-expanded") == "true"


def test_menus_do_painel_funcionam_e_chip_mantem_foco(abrir):
    pg = abrir()
    pg.click(".filtros-resumo")
    pg.click("#periodo-btn")
    assert pg.is_visible(".painel-periodo")
    pg.click("#mais-btn")
    assert not pg.is_visible(".painel-periodo") and pg.is_visible(".painel-filtros")
    pg.click('[data-sexo="Feminino"]')
    pg.wait_for_selector('[data-sexo="Feminino"][aria-pressed="true"]')
    assert painel_aberto(pg) and pg.is_visible(".painel-filtros")
    assert pg.evaluate("document.activeElement.dataset.sexo") == "Feminino"
    pg.click("#limpar-extras")


def test_selo_conta_grupos_e_nao_opcoes(abrir):
    pg = abrir()
    pg.click(".filtros-resumo")
    pg.click("#mais-btn")
    faixas = pg.locator("[data-faixa]")
    for i in range(3):
        faixas.nth(i).click()
        pg.wait_for_selector(f"[data-faixa]:nth-child({i + 1})[aria-pressed='true']")
    assert pg.inner_text(".filtros-resumo .badge [aria-hidden]") == "1"
    assert pg.inner_text(".filtros-resumo .badge .so-leitor") == "1 filtro a mais"  # o leitor de tela ouve a frase
    pg.click("#limpar-extras")


def test_estado_dos_filtros_coerente_entre_telas(abrir):
    pg = abrir()
    pg.click(".filtros-resumo")
    for tela in ("atencao", "mapa", "perfil", "qualidade", "visao-geral"):
        pg.evaluate(f"location.hash = '#/{tela}'")
        pg.wait_for_function(f"location.hash.startsWith('#/{tela}') && document.querySelector('#pagina .rodape')", timeout=20000)
        botao = pg.locator(".filtros-resumo")
        assert botao.count() == 1, tela
        assert (botao.get_attribute("aria-expanded") == "true") == painel_aberto(pg), tela
        assert pg.evaluate("document.documentElement.scrollWidth <= innerWidth"), tela


def test_no_notebook_filtros_sempre_a_vista(abrir):
    pg = abrir(tamanho=NOTEBOOK)
    assert not pg.is_visible(".filtros-resumo")
    assert painel_aberto(pg)
    # a contagem continua à direita, na mesma linha dos campos (display: contents)
    fim = pg.locator(".filtros-fim").bounding_box()
    agravo = pg.locator(".campo-agravo").bounding_box()
    assert fim["x"] > agravo["x"]


# ------------------------------------------------------------ faixa de indicadores

PIOR_CASO = """() => {
  const valores = ["123.456", "123.456", "1.234,5", "12.345", "100,00%", "31/12/2006"];
  document.querySelectorAll(".kpi-valor").forEach((v, i) => { v.textContent = valores[i % valores.length]; });
  return [...document.querySelectorAll(".kpi-valor")].filter((v) => v.scrollWidth > v.clientWidth).map((v) => v.textContent);
}"""


@pytest.mark.parametrize("largura", [1366, 1280, 1050, 900, 390])
def test_valores_cabem_no_quadro(abrir, largura):
    pg = abrir(tamanho={"width": largura, "height": 800})
    assert pg.evaluate(PIOR_CASO) == []


def test_seis_indicadores_numa_linha_no_notebook(abrir):
    pg = abrir(tamanho=NOTEBOOK)
    topos = pg.evaluate("[...document.querySelectorAll('#kpis .kpi')].map((k) => k.getBoundingClientRect().top)")
    assert len(topos) == 6 and len(set(topos)) == 1


def test_quatro_quadros_da_qualidade_cabem(abrir):
    pg = abrir(tela="qualidade", tamanho=NOTEBOOK)
    assert pg.locator(".kpis.quatro .kpi").count() == 4
    assert pg.evaluate(PIOR_CASO) == []


def com_variacao_e_percentuais(pg):
    """Imita dengue com dois anos baixados: variação anual, percentual de confirmados e hospitalização."""
    def meta(rota):
        r = rota.fetch()
        d = r.json()
        for a in d["agravos"]:
            a.update(todos_casos=False, provaveis=True, anos=[a["anos"][0] - 1, *a["anos"]])
        rota.fulfill(response=r, body=json.dumps(d))
    pg.route("**/api/meta*", meta)
    return {"variacao": {"ano": 2006, "ano_anterior": 2005, "semana": 50, "notificacoes": 12.3, "confirmados": -45.6,
                         "obitos": 100.0}, "notificacoes": 234567, "confirmados": 123456, "hospitalizados": 8,
            "hosp_informado": 80}


@pytest.mark.parametrize("caso", ["amostra", "dengue"])
@pytest.mark.parametrize("tamanho", [COMPUTADOR, NOTEBOOK, {"width": 1050, "height": 800}, CELULAR],
                         ids=["computador", "notebook", "1050", "celular"])
def test_esqueleto_tem_a_altura_dos_indicadores(navegador, endereco, tamanho, caso):
    """A curva não pode pular quando os números chegam."""
    ctx = navegador.new_context(viewport=tamanho)
    pg = ctx.new_page()
    extra = com_variacao_e_percentuais(pg) if caso == "dengue" else {}
    presos = []
    pg.route("**/api/visao?*", lambda rota: presos.append(rota))
    pg.goto(f"{endereco}/#/visao-geral")
    pg.wait_for_selector("#kpis .esqueleto-kpis")
    antes = pg.evaluate("document.querySelector('#kpis').getBoundingClientRect().height")
    prazo = time.monotonic() + 15
    while not presos:
        assert time.monotonic() < prazo, "a tela não pediu /api/visao em 15 s"
        pg.wait_for_timeout(20)
    r = presos[0].fetch()
    d = r.json()
    d["indicadores"].update(extra)
    presos[0].fulfill(response=r, body=json.dumps(d))
    pg.wait_for_selector("#kpis .kpi-valor:not(.esqueleto-kpis *)")
    depois = pg.evaluate("document.querySelector('#kpis').getBoundingClientRect().height")
    ctx.close()
    assert abs(depois - antes) <= 8, (antes, depois)


# ------------------------------------------------------------ impressão, nomes longos e acessibilidade

def test_impressao_sem_filtros_e_indicadores_inteiros(abrir):
    pg = abrir(tamanho={"width": 794, "height": 1123})  # folha A4 a 96 dpi
    pg.emulate_media(media="print")
    assert not pg.is_visible(".filtros") and not pg.is_visible(".filtros-resumo")
    assert pg.evaluate(PIOR_CASO) == []
    assert sem_rolagem_lateral(pg)


def test_nomes_longos_nao_criam_rolagem_lateral_no_celular(abrir):
    pg = abrir()
    pg.click(".filtros-resumo")
    pg.evaluate("""() => {
      document.querySelector('#f-agravo option:checked').textContent = 'Acidente de trabalho com exposição a material biológico';
      document.querySelector('#f-mun option:checked').textContent = 'São Luiz do Anauá de Cima e Baixo do Norte (RR)';
    }""")
    assert sem_rolagem_lateral(pg)
    caixa = pg.locator(".filtros").bounding_box()
    for sel in ("#f-agravo", "#f-mun"):
        b = pg.locator(sel).bounding_box()
        assert b["x"] >= caixa["x"] and b["x"] + b["width"] <= caixa["x"] + caixa["width"], sel
    assert "Acidente" in pg.get_attribute("#f-agravo", "title")


def test_campos_seguem_na_arvore_de_acessibilidade_no_notebook(abrir):
    """display: contents no invólucro não pode esconder os campos de quem usa leitor de tela."""
    pg = abrir(tamanho=NOTEBOOK)
    for nome in ("Agravo", "Município", "Contar por"):
        assert pg.get_by_role("combobox", name=nome).is_visible(), nome
    assert pg.get_by_role("button", name="Mais filtros").is_visible()


@pytest.mark.parametrize("largura", [1280, 1050, 900, 390])
def test_nenhum_quadro_sozinho_na_linha(abrir, largura):
    pg = abrir(tamanho={"width": largura, "height": 800})
    topos = pg.evaluate("[...document.querySelectorAll('#kpis .kpi')].map((k) => Math.round(k.getBoundingClientRect().top))")
    linhas = {t: topos.count(t) for t in topos}
    assert len(set(linhas.values())) == 1, linhas


def test_impressao_tres_mais_tres(abrir):
    pg = abrir(tamanho={"width": 794, "height": 1123})
    pg.emulate_media(media="print")
    topos = pg.evaluate("[...document.querySelectorAll('#kpis .kpi')].map((k) => Math.round(k.getBoundingClientRect().top))")
    assert sorted({t: topos.count(t) for t in topos}.values()) == [3, 3]


# ------------------------------------------------------------ regional de saúde e vários municípios (N18)

def escolher(pg, valor):
    """Escolhe ``valor`` na lista de município e espera a tela ser redesenhada."""
    antigo = pg.query_selector("#f-mun")
    pg.select_option("#f-mun", valor)
    pg.wait_for_function("el => !el.isConnected", arg=antigo)


def test_regional_e_varios_municipios(abrir):
    pg = abrir(tamanho=COMPUTADOR)
    regional = pg.locator('#f-mun optgroup[label="Regionais de saúde"] option').first.get_attribute("value")
    meta = pg.evaluate("fetch('/api/meta').then((r) => r.json())")
    da_regional = sorted(m["cod6"] for m in meta["municipios"] if m["regional_cod"] == regional[2:])
    with pg.expect_request(lambda r: "/api/visao?" in r.url) as pedido:
        escolher(pg, regional)
    # a consulta leva exatamente os municípios da regional (é o que conta nos números da tela)
    assert parse_qs(urlparse(pedido.value.url).query)["mun"] == [",".join(da_regional)]
    assert pg.eval_on_selector("#f-mun", "el => el.value") == regional
    assert f"reg={regional[2:]}" in pg.url and "mun=" not in pg.url
    muns = pg.locator('#f-mun optgroup[label="Municípios"] option')
    a, b = muns.nth(0).get_attribute("value"), muns.nth(1).get_attribute("value")
    escolher(pg, a)  # município no lugar da regional: nunca os dois juntos
    assert "reg=" not in pg.url and pg.locator("[data-tirar-mun]").count() == 1
    assert pg.eval_on_selector("#f-mun", "el => el.selectedOptions[0].text") == "Acrescentar município"
    escolher(pg, b)
    assert pg.locator("[data-tirar-mun]").count() == 2 and f"mun={a},{b}" in pg.url
    antigo = pg.query_selector("#f-mun")
    pg.click(f'[data-tirar-mun="{a}"]')
    pg.wait_for_function("el => !el.isConnected", arg=antigo)
    assert pg.locator("[data-tirar-mun]").count() == 1
    assert pg.evaluate("document.activeElement.id") == "f-mun"  # o botão sumiu: o foco não se perde


def test_mapa_e_tabela_por_regional(abrir):
    pg = abrir("mapa", COMPUTADOR)
    pg.wait_for_selector("#tab-mun tbody tr")
    regs = pg.evaluate("import('/static/js/nucleo/filtros.js').then((m) => fetch('/api/mapa?' + m.query())).then((r) => r.json())")
    n_mun = pg.locator("#tab-mun tbody tr").count()
    pg.click('[data-por="reg"]')
    # uma linha por regional, com o nome da regional na primeira coluna
    assert pg.locator("#tab-mun tbody tr").count() == len(regs["regionais"]) > 1
    assert pg.inner_text("#tit-tabela") == "Regionais de saúde"
    assert pg.locator('#tab-mun th[data-col="regional"]').count() == 1
    assert pg.locator('#tab-mun th[data-col="incidencia_suavizada"], [data-medida="alerta"]:not([hidden])').count() == 0
    # no mapa, os municípios de uma mesma regional têm a mesma cor
    cores = pg.evaluate("""(muns) => { const reg = Object.fromEntries(muns.map((m) => [m.cod6, m.regional_cod])), c = {};
        document.querySelectorAll('path.mun').forEach((p) => (c[reg[p.dataset.cod]] ??= new Set()).add(p.getAttribute('fill')));
        return Object.values(c).map((s) => s.size); }""", regs["municipios"])
    assert cores and max(cores) == 1
    with pg.expect_request(lambda r: "formato=regionais" in r.url):
        pg.click("#exp-mun")
    # tela desenhada de novo (outro filtro, ida e volta) com a visão por regional: ordenada pela medida do mapa
    antiga = pg.query_selector("#tab-mun table")
    pg.evaluate("import('/static/js/nucleo/estado.js').then((m) => m.renderizar())")
    pg.wait_for_function("el => !el.isConnected", arg=antiga)
    pg.wait_for_selector("#tab-mun tbody tr")
    medida = pg.evaluate("import('/static/js/nucleo/estado.js').then((m) => m.estado.medida)")
    assert pg.get_attribute("#tab-mun th[aria-sort]", "data-col") == medida
    pg.fill("#busca-mun", "Regional que não existe")
    pg.click('[data-por="mun"]')
    assert pg.input_value("#busca-mun") == ""  # a busca de uma tabela não vale para a outra
    assert pg.locator("#tab-mun tbody tr").count() == n_mun
    assert pg.inner_text("#tit-tabela") == "Municípios"


# ------------------------------------------------------------ data de cada ano e limpar filtros (N30)

def com_varios_anos(pg, falta=None):
    """Acrescenta à amostra (2006) os anos de 2001 a 2008 (menos ``falta``), com as datas dos arquivos e um ano sem data."""
    def meta(rota):
        r = rota.fetch()
        d = r.json()
        d["publico"] = False
        for a in d["agravos"]:
            a.update(todos_casos=False, provaveis=True, anos=[a for a in range(2001, 2009) if a != falta],
                     datas={str(ano): f"2026-05-{ano - 2000:02d}" for ano in range(2001, 2008)})
        outro = {**d["agravos"][0], "codigo": "DENG", "nome": "Dengue"}
        d["agravos"].append(outro)  # o padrão é a dengue, quando existe
        rota.fulfill(response=r, body=json.dumps(d))
    pg.route("**/api/meta*", meta)


def abrir_varios_anos(navegador, endereco, tamanho, tela="perfil", falta=None):
    ctx = navegador.new_context(viewport=tamanho)
    pg = ctx.new_page()
    com_varios_anos(pg, falta)
    pg.goto(f"{endereco}/#/{tela}")
    pg.wait_for_selector("#pagina .rodape", timeout=20000)
    return pg


@pytest.mark.parametrize("tamanho", [COMPUTADOR, CELULAR], ids=["computador", "celular"])
def test_rodape_mostra_a_data_de_cada_ano_do_periodo(navegador, endereco, tamanho):
    pg = abrir_varios_anos(navegador, endereco, tamanho)
    pg.evaluate("import('/static/js/nucleo/filtros.js').then((m) => m.mudarFiltro({ ini: 2006, fim: 2008 }))")
    pg.wait_for_function("document.querySelector('.rodape-datas')?.textContent.includes(': 2006')")
    texto = pg.inner_text(".rodape-datas").replace("\u00a0", " ")
    assert texto == ("Data do arquivo do DATASUS de cada ano (Dengue): "
                     "2006 – 06/05/2026; 2007 – 07/05/2026; 2008 – não informada")
    assert sem_rolagem_lateral(pg)
    # avalia a última semana de todos os agravos: as datas do agravo e do período da barra enganariam
    pg.evaluate("location.hash = '#/atencao'")
    pg.wait_for_function("location.hash.startsWith('#/atencao?') && document.querySelector('#pagina .rodape')")
    assert pg.locator(".rodape-datas").count() == 0
    pg.evaluate("location.hash = '#/sobre'")
    pg.wait_for_function("location.hash === '#/sobre' && document.querySelector('#pagina .rodape')")
    assert pg.locator(".rodape-datas").count() == 0  # tela sem período escolhido
    pg.context.close()


@pytest.mark.parametrize("tamanho", [COMPUTADOR, CELULAR], ids=["computador", "celular"])
def test_exige_atencao_mostra_a_data_do_arquivo_de_cada_agravo(navegador, endereco, tamanho):
    def atencao(rota):
        r = rota.fetch()
        d = r.json()
        d["itens"] = [{**d["itens"][0], "agravo": cod, "nome": cod, "arquivo": arquivo} for cod, arquivo in (
            ("DENG", {"ano": 2026, "data": "2026-05-12"}), ("HANS", {"ano": 2025, "data": None}), ("ZIKA", None))]
        rota.fulfill(response=r, body=json.dumps(d))

    ctx = navegador.new_context(viewport=tamanho)
    pg = ctx.new_page()
    pg.route("**/api/atencao*", atencao)
    pg.goto(f"{endereco}/#/atencao")
    pg.wait_for_selector(".atencao-linha", timeout=20000)
    textos = {cod: pg.inner_text(f'.atencao-linha[data-agravo="{cod}"]') for cod in ("DENG", "HANS", "ZIKA")}
    assert "Arquivo do DATASUS de 2026, gerado em 12/05/2026" in textos["DENG"]
    assert "Arquivo do DATASUS de 2025, data não informada" in textos["HANS"]
    assert "Arquivo do DATASUS" not in textos["ZIKA"]
    assert sem_rolagem_lateral(pg)
    ctx.close()


ESTADO = """() => import('/static/js/nucleo/estado.js').then((m) => (
  { f: structuredClone(m.estado.f), clique: m.estado.cliqueFiltro, guardado: JSON.parse(localStorage.getItem('filtros')) }))"""


@pytest.mark.parametrize("tamanho", [COMPUTADOR, CELULAR], ids=["computador", "celular"])
def test_limpar_todos_volta_ao_que_se_ve_na_primeira_abertura(navegador, endereco, tamanho):
    pg = abrir_varios_anos(navegador, endereco, tamanho)
    inicial, url = pg.evaluate(ESTADO), pg.url
    assert inicial["f"]["agravo"] == "DENG" and (inicial["f"]["ini"], inicial["f"]["fim"]) == (2003, 2008)
    pg.evaluate("""() => import('/static/js/nucleo/filtros.js').then((m) => {
      m.mudarFiltro({ agravo: 'ACBI', ini: 2002, fim: 2004, local: 'not', contagem: 'todas', sexo: ['Feminino'],
                      ufs: ['PR'], semini: 2, semfim: 9 });
      m.mudarFiltro({ mun: [m.municipiosDaArea()[0].cod6] });
      m.filtrarPeloGrafico({ faixa: ['20-29'] }, 'faixa etária 20-29');
    })""")
    pg.wait_for_selector("#desfazer-clique")
    mudado = pg.evaluate(ESTADO)["f"]
    # todo filtro foi mesmo mudado (menos a regional, que não convive com município): um campo novo entra aqui
    assert {k for k in inicial["f"] if mudado[k] == inicial["f"][k]} <= {"reg"}
    if tamanho is CELULAR:
        pg.click(".filtros-resumo")
    pg.focus("#limpar-filtros")
    pg.keyboard.press("Enter")
    pg.wait_for_function("document.querySelector('#anuncio').textContent === 'Todos os filtros voltaram ao padrão.'")
    depois = pg.evaluate(ESTADO)
    assert {**depois["f"], "_todasEscolhida": None} == {**inicial["f"], "_todasEscolhida": None}
    assert not depois["f"]["_todasEscolhida"]
    assert depois["guardado"] == depois["f"] and depois["clique"] is None
    assert pg.url == url
    assert pg.locator("#desfazer-clique").count() == 0
    assert pg.evaluate("document.activeElement.id") == "limpar-filtros"  # o foco não se perde no redesenho
    pg.select_option("#f-local", "not")  # os controles novos seguem ligados ao mesmo estado
    pg.wait_for_function("location.hash.includes('local=not')")
    pg.context.close()


@pytest.mark.parametrize(("falta", "ini"), [(None, 2003), (2003, 2004)], ids=["todos-os-anos", "sem-2003"])
def test_atalho_ultimos_6_anos_volta_ao_periodo_inicial(navegador, endereco, falta, ini):
    pg = abrir_varios_anos(navegador, endereco, COMPUTADOR, falta=falta)
    assert pg.inner_text("#periodo-btn") == f"{ini} – 2008"
    pg.click("#periodo-btn")  # o menu continua aberto depois de cada atalho
    for atalho, texto in (("Todos", "2001 – 2008"), ("Últimos 6 anos", f"{ini} – 2008"), ("Último ano", "2008")):
        pg.click(f"#periodo .atalhos >> text='{atalho}'")
        pg.wait_for_function("t => document.querySelector('#periodo-btn').textContent === t", arg=texto, timeout=5000)
    pg.context.close()
