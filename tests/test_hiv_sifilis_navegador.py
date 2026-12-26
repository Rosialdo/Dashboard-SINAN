"""Telas do site publicado em HIV, aids e sífilis, no navegador (ISSUE #125). Fichas inventadas."""

import os

import pytest

from tests.test_favoritos_navegador import publicado  # noqa: F401
from tests.test_primeira_tela import CELULAR, NOTEBOOK, abrir, endereco, navegador, sem_rolagem_lateral  # noqa: F401
from tests.test_publicacao_hiv_sifilis import BV, PACARAIMA, estado, gravar

SIFA = "agravo=SIFA&ini=2024&fim=2024&contagem=confirmados"


@pytest.fixture
def tela(publicado, dados_dengue, abrir):  # noqa: F811
    gravar(dados_dengue, estado(), ["SIFA"])

    def _abrir(nome, extra="", tamanho=NOTEBOOK):
        pg = abrir(f"visao-geral?{SIFA}{extra}", tamanho)
        if nome != "visao-geral":  # ``abrir`` espera os quadros do topo, que nem toda tela tem aqui
            pg.evaluate(f"location.hash = location.hash.replace('visao-geral', '{nome}')")
            pg.wait_for_selector("#atencao p" if nome == "atencao" else "#kpis:not(:has(.esqueleto))")
        pg.wait_for_timeout(300)
        if pasta := os.environ.get("SINAN_CAPTURAS"):
            pg.screenshot(path=f"{pasta}/{nome}{extra.replace('&', '_')}_{tamanho['width']}.png", full_page=True)
        assert sem_rolagem_lateral(pg)
        texto = pg.inner_text("#pagina")
        assert not {"NaN", "undefined", "null"} & set(texto.split())
        return pg
    return _abrir


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR])
def test_mapa_mostra_o_texto_no_lugar_do_numero(tela, tamanho):
    pg = tela("mapa", tamanho=tamanho)
    linha = " ".join(pg.locator("#tab-mun tbody tr", has_text="Pacaraima").inner_text().split())
    assert "Pacaraima" in linha
    pg.locator('[data-medida="casos"]').click()
    assert "menos de 5" in pg.locator("#tab-mun tbody tr", has_text="Pacaraima").inner_text()
    assert "Menos de 5 ou não mostrado" in pg.inner_text("#mapa-area .escala")
    assert pg.locator(f'path.mun[data-cod="{PACARAIMA}"]').get_attribute("fill") == "url(#sem-dado)"
    assert "menos de 5" in pg.inner_text("#nota-protegido")
    assert "não mostra o nível da semana" in pg.inner_text("#alerta-indisponivel")
    assert pg.locator("#ver-por").is_hidden() and pg.locator('[data-medida="incidencia_suavizada"]').is_hidden()
    pg.select_option("#sel-mun", PACARAIMA)
    assert "menos de 5" in pg.inner_text("#lateral") and "Incidência" not in pg.inner_text("#lateral")
    if tamanho is NOTEBOOK:
        pg.locator(f'path.mun[data-cod="{PACARAIMA}"]').hover()
        assert "menos de 5" in pg.inner_text("#tooltip")


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR])
@pytest.mark.parametrize("mun, casos", [(PACARAIMA, "menos de 5"), (BV, "35")])
def test_municipio_so_mostra_o_total(tela, tamanho, mun, casos):
    pg = tela("visao-geral", f"&mun={mun}", tamanho)
    assert casos in pg.locator("#kpis .kpi", has_text="Confirmados").inner_text()
    assert "não mostrado" in pg.locator("#kpis .kpi", has_text="Última notificação").inner_text()
    for g in ("semana", "ano", "mes"):
        assert "HIV, aids e sífilis" in pg.inner_text(f"#g-{g}")
    pg = tela("perfil", f"&mun={mun}", tamanho)
    assert "HIV, aids e sífilis" in pg.inner_text("#aviso-protegido") and pg.locator("#g-pir").is_hidden()
    pg = tela("qualidade", f"&mun={mun}", tamanho)
    assert "HIV, aids e sífilis" in pg.inner_text("#kpis")
    pg = tela("atencao", f"&mun={mun}", tamanho)
    pg.wait_for_selector("#nao-mostrados")
    assert "Sífilis adquirida" in pg.inner_text("#nao-mostrados")


def test_estado_continua_com_curva_e_perfil(tela):
    pg = tela("visao-geral")
    pg.wait_for_selector("#g-semana .main-svg")
    assert "49" in pg.locator("#kpis .kpi", has_text="Confirmados").inner_text()
    pg = tela("perfil")
    pg.wait_for_selector("#b-raca .barras")
