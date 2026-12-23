"""Largura da tabela e indicadores do painel lateral da tela do mapa, no navegador (ISSUE #65)."""

import json
from datetime import date

import pytest

from sinan.api import servicos
from tests.test_favoritos_navegador import publicado  # noqa: F401
from tests.test_primeira_tela import CELULAR, NOTEBOOK, abrir, endereco, navegador, sem_rolagem_lateral  # noqa: F401
from tests.test_recortes import FICHAS, PACARAIMA, _gravar, raiz  # noqa: F401

CABE = "e => e.scrollWidth <= e.clientWidth"
COLUNAS = ["municipio", "uf", "regional", "alerta", "casos", "incidencia", "incidencia_suavizada", "obitos", "populacao"]


@pytest.fixture
def mapa(raiz, abrir, monkeypatch):  # noqa: F811
    """Abre o mapa da dengue com fichas inventadas; os anos anteriores dão histórico ao alerta da semana."""
    anos = range(2018, 2025)
    (raiz / "inventario.json").write_text(json.dumps(
        {f"DENG_{a}": {"agravo": "DENG", "ano": a, "ufs": ["RR"]} for a in anos}), encoding="utf-8")
    monkeypatch.setattr(servicos, "data_referencia", lambda agravo: date(2024, 1, 17))  # semana das fichas de 2024

    def _abrir(tamanho=NOTEBOOK, filtros="", tema="claro"):
        for ano in anos[:-1]:
            _gravar(raiz, FICHAS[4:], ano=ano)
        _gravar(raiz, FICHAS)
        pg = abrir("mapa?agravo=DENG&ini=2024&fim=2024&contagem=confirmados" + filtros, tamanho, tema)
        pg.wait_for_selector("#tab-mun tbody tr")
        return pg
    return _abrir


def linhas_do_painel(pg) -> list[list[str]]:
    """Nomes dos indicadores do painel lateral, agrupados pela linha em que aparecem."""
    linhas = {}
    for nome, topo in pg.evaluate("""[...document.querySelectorAll('.mini-kpis > div')].map((k) =>
            [k.querySelector('.r').textContent, Math.round(k.getBoundingClientRect().top)])"""):
        linhas.setdefault(topo, []).append(nome)
    return list(linhas.values())


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR], ids=["notebook", "celular"])
@pytest.mark.parametrize("tema", ["claro", "escuro"])
def test_tabela_cabe_sem_rolagem(mapa, tamanho, tema):
    pg = mapa(tamanho, tema=tema)
    assert pg.eval_on_selector_all("#tab-mun th", "ths => ths.map((t) => t.dataset.col)") == COLUNAS
    # o texto mais longo do alerta está na tabela: é o pior caso da largura
    assert "faixa histórica zero" in pg.text_content("#tab-mun")
    assert pg.eval_on_selector("#tab-mun .tabela-wrap", CABE)
    if tamanho is CELULAR:  # com o texto do alerta à vista, a coluna mais larga
        pg.click('[data-medida="alerta"]')
        assert pg.is_visible('#tab-mun td:has-text("faixa histórica zero")')
        assert pg.eval_on_selector("#tab-mun .tabela-wrap", CABE)


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR], ids=["notebook", "celular"])
def test_quatro_indicadores_em_duas_linhas_de_dois(mapa, tamanho):
    pg = mapa(tamanho)
    pg.select_option("#sel-mun", PACARAIMA)
    assert linhas_do_painel(pg) == [["Incidência", "Incidência suavizada"], ["Casos confirmados", "Óbitos"]]
    esquerda = pg.eval_on_selector_all(".mini-kpis > div", "ks => ks.map((k) => k.getBoundingClientRect().left)")
    assert esquerda[0] == esquerda[2] and esquerda[1] == esquerda[3]
    alturas = pg.eval_on_selector_all(".mini-kpis .v", "vs => vs.map((v) => Math.round(v.getBoundingClientRect().top))")
    assert alturas[0] == alturas[1] and alturas[2] == alturas[3]  # números da mesma linha, alinhados
    assert sem_rolagem_lateral(pg)


def test_dois_ou_tres_indicadores_numa_linha(mapa):
    assert linhas_do_painel(mapa()) == [["Incidência", "Casos confirmados", "Óbitos"]]  # total da área
    pg = mapa(filtros="&local=not")
    pg.select_option("#sel-mun", PACARAIMA)
    assert linhas_do_painel(pg) == [["Casos confirmados", "Óbitos"]]


def conferir_tres_indicadores(pg, nomes):
    """Uma linha só, números na mesma altura e unidade em até duas linhas."""
    assert linhas_do_painel(pg) == [nomes]
    assert len(set(pg.eval_on_selector_all(".mini-kpis .v", "vs => vs.map((v) => Math.round(v.getBoundingClientRect().top))"))) == 1
    linhas = pg.eval_on_selector_all(".mini-kpis .s", """ss => ss.map((s) => {
        const r = document.createRange(); r.selectNodeContents(s);
        return new Set([...r.getClientRects()].map((c) => Math.round(c.top))).size; })""")
    assert linhas and max(linhas) <= 2
    assert pg.eval_on_selector_all(".mini-kpis > div", "ks => ks.every((k) => k.scrollWidth <= k.clientWidth)")


@pytest.mark.parametrize("largura", [1366, 1400])
def test_tres_indicadores_alinhados_no_total_da_area(mapa, largura):
    conferir_tres_indicadores(mapa({"width": largura, "height": 650}), ["Incidência", "Casos confirmados", "Óbitos"])


@pytest.mark.parametrize("largura", [1366, 1400])
def test_tres_indicadores_alinhados_no_publicado(publicado, mapa, largura):  # noqa: F811
    pg = mapa({"width": largura, "height": 650})
    pg.select_option("#sel-mun", PACARAIMA)
    conferir_tres_indicadores(pg, ["Incidência", "Incidência suavizada", "Casos confirmados"])


def test_publicado_com_municipio_fica_numa_linha(publicado, mapa):  # noqa: F811
    assert linhas_do_painel(mapa(filtros=f"&mun={PACARAIMA}")) == [["Incidência", "Casos confirmados"]]


def test_unidade_menor_no_titulo_sem_mudar_o_nome_lido(mapa):
    pg = mapa()
    for nome in ("Incidência (por 100 mil hab./ano)", "Suavizada (por 100 mil hab./ano)"):
        titulo = pg.locator("#tab-mun").get_by_role("button", name=nome, exact=True)
        assert titulo.count() == 1
        titulo.click()
        assert pg.inner_text("#ordem-mun") == f"Tabela ordenada por {nome}, em ordem decrescente."
        assert pg.locator("#tab-mun th[aria-sort]").inner_text().split("\n")[0] == nome.split(" (")[0] + " ↓"


def test_impressao_mantem_as_margens_da_folha(mapa):
    pg = mapa(tamanho={"width": 794, "height": 1123})  # folha A4 a 96 dpi
    pg.emulate_media(media="print")
    assert pg.eval_on_selector("#tab-mun td", "e => getComputedStyle(e).padding") == "3px 4px"
    assert pg.eval_on_selector("#tab-mun .tabela-wrap", CABE)
