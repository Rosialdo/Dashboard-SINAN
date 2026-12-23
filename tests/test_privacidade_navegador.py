"""Números cortados no site publicado ("menos de 5"), no navegador (ISSUE #53)."""

import pytest

from tests.test_favoritos_navegador import publicado  # noqa: F401
from tests.test_primeira_tela import CELULAR, NOTEBOOK, abrir, endereco, navegador, sem_rolagem_lateral  # noqa: F401
from tests.test_publicacao import DENGUE, PEQUENOS, _gravar_dengue


@pytest.fixture
def tela(publicado, dados_dengue, abrir):  # noqa: F811
    def _abrir(nome, fichas=PEQUENOS, tamanho=NOTEBOOK, extra="", tema="claro"):
        _gravar_dengue(dados_dengue, fichas)
        return abrir(f"{nome}?{DENGUE}&contagem=confirmados{extra}", tamanho, tema)
    return _abrir


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR])
def test_perfil_mostra_o_texto_e_o_motivo(tela, tamanho):
    pg = tela("perfil", tamanho=tamanho)
    pg.wait_for_selector("#b-evolucao .barras")
    linhas = pg.locator("#b-evolucao .barra-linha").all_inner_texts()
    assert [" ".join(t.split()) for t in linhas] == [
        "Cura 40 · 72,7%", "Não informado não mostrado", "Óbito pelo agravo notificado menos de 5"]
    assert "números de 1 a 4 aparecem como “menos de 5”" in pg.inner_text("#b-evolucao")
    assert "“Não mostrado” pode ser qualquer número" in pg.inner_text("#b-evolucao")
    assert pg.locator("#b-raca .barras + p").count() == 0  # os outros quadros não levam o aviso
    kpis = pg.inner_text("#kpis")
    assert "menos de 5" in kpis and "não mostrado" in kpis and "NaN" not in pg.inner_text("#pagina")
    dica = pg.locator("#kpis .kpi", has_text="Óbitos").locator(".info").get_attribute("aria-label")
    assert "menos de 5" in dica and "recorte por município" not in dica
    assert sem_rolagem_lateral(pg)
    for el in pg.locator("#b-evolucao .barra-num, #kpis .kpi-oculto").all():
        assert el.evaluate("e => e.scrollWidth <= e.clientWidth || getComputedStyle(e).display === 'inline'")


def test_poucos_casos_e_municipio_tem_motivos_diferentes(tela):
    pg = tela("perfil", [(3, {})])
    pg.wait_for_selector("#b-raca .barras")
    assert "há poucos casos" in pg.inner_text("#b-evolucao")
    pg = tela("perfil", extra="&mun=140010")
    pg.wait_for_selector("#b-raca .barras")
    assert "recorte por município" in pg.inner_text("#b-evolucao")
    assert "não mostrado por município" in pg.inner_text("#kpis")


def test_mapa_e_outras_variaveis(tela):
    pg = tela("mapa")
    pg.wait_for_selector("#lateral .mini-kpis")
    assert "menos de 5" in pg.inner_text("#lateral")
    pg.evaluate("location.hash = location.hash.replace('mapa', 'variaveis')")  # esta tela não tem os quadros do topo
    pg.locator("#lista-vars button", has_text="Gestante").click()
    pg.wait_for_selector("#var-corpo .barras.com-oculto")
    assert "55 " in pg.inner_text("#var-sub")  # o total continua exato
    assert "80,0%" in pg.inner_text("#var-corpo")  # e é a base do percentual: 44 de 55
