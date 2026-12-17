"""Primeira tela compacta (N15), no navegador de verdade: Playwright com o Chrome instalado.

Sem Chrome, os testes são pulados; na integração contínua (CI definida), falham, para a
tela não ficar sem conferência.
"""

from __future__ import annotations

import os
import shutil
import socket
import threading
import time

import pytest

sync_api = pytest.importorskip("playwright.sync_api")
CHROME = shutil.which("google-chrome") or shutil.which("chrome")
pytestmark = pytest.mark.skipif(not CHROME and not os.environ.get("CI"), reason="Chrome não instalado")

NOTEBOOK = {"width": 1366, "height": 650}  # área útil de uma tela 1366×768, sem abas e barra do navegador
CELULAR = {"width": 390, "height": 844 - 94}
COMPUTADOR = {"width": 1920, "height": 1080}


@pytest.fixture(scope="module")
def endereco(dados_teste):
    import uvicorn

    from sinan.api import app

    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        porta = s.getsockname()[1]
    servidor = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=porta, log_level="warning"))
    t = threading.Thread(target=servidor.run, daemon=True)
    t.start()
    while not servidor.started:
        time.sleep(0.05)
    yield f"http://127.0.0.1:{porta}"
    servidor.should_exit = True
    t.join(5)


@pytest.fixture(scope="module")
def navegador():
    with sync_api.sync_playwright() as p:
        nav = p.chromium.launch(channel="chrome")
        yield nav
        nav.close()


@pytest.fixture
def abrir(navegador, endereco):
    """Abre uma tela com o tamanho dado e espera os indicadores (e a curva, na visão geral)."""
    paginas = []

    def _abrir(tela="visao-geral", tamanho=CELULAR, tema="claro"):
        ctx = navegador.new_context(viewport=tamanho, color_scheme="dark" if tema == "escuro" else "light")
        pg = ctx.new_page()
        pg.add_init_script(f"localStorage.setItem('tema', JSON.stringify('{tema}'))")
        pg.goto(f"{endereco}/#/{tela}")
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


AINDA_ALTA = pytest.mark.xfail(strict=True, reason="indicadores ainda altos (próximo passo da N15)")


@pytest.mark.parametrize("tamanho", [pytest.param(NOTEBOOK, marks=AINDA_ALTA), pytest.param(CELULAR, marks=AINDA_ALTA), COMPUTADOR],
                         ids=["notebook", "celular", "computador"])
@pytest.mark.parametrize("tema", ["claro", "escuro"])
def test_curva_aparece_na_primeira_tela(abrir, tamanho, tema):
    pg = abrir(tamanho=tamanho, tema=tema)
    assert pg.evaluate("scrollY") == 0
    assert area_do_grafico_visivel(pg) >= 120
    assert sem_rolagem_lateral(pg)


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
    valor = pg.locator("#f-mun option").nth(1).get_attribute("value")
    pg.select_option("#f-mun", valor)
    pg.wait_for_function(f"document.querySelector('#f-mun').value === '{valor}'")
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
    assert pg.inner_text(".filtros-resumo .badge") == "1"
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
