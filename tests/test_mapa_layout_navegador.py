"""Largura da tabela e indicadores do painel lateral da tela do mapa, no navegador (ISSUE #65)."""

import json
from datetime import date

import pytest

from sinan.api import servicos
from tests.test_favoritos_navegador import publicado  # noqa: F401
from tests.test_primeira_tela import CELULAR, NOTEBOOK, abrir, endereco, navegador, sem_rolagem_lateral  # noqa: F401
from tests.test_recortes import BONFIM, FICHAS, PACARAIMA, _gravar, raiz  # noqa: F401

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


FALTAM = "Sem histórico suficiente (são precisos 5 anos anteriores completos"
POUCOS = "Sem histórico suficiente (sobraram menos de 5 anos depois de tirar os que tiveram muito mais casos"


@pytest.fixture
def motivos(monkeypatch):
    """Troca o nível calculado pelos motivos dados, {cod6: motivo}; com ``geral``, nenhum município tem nível."""
    real = servicos.alerta_municipios

    def _trocar(por_municipio, geral=False):
        def alerta(f, area):
            s, r = real(f, area)
            sem_nivel = r["cod6"].map(por_municipio)
            r["alerta_motivo"] = sem_nivel.astype(object).where(sem_nivel.notna(), None)
            r["alerta"] = r["alerta"].where(sem_nivel.isna(), None)
            return None if geral else s, r
        monkeypatch.setattr(servicos, "alerta_municipios", alerta)
    return _trocar


def _conferir_motivos(pg, fim_faltam, fim_poucos):
    for cod, texto in ((BONFIM, FALTAM + fim_faltam), (PACARAIMA, POUCOS + fim_poucos)):
        pg.select_option("#sel-mun", cod)
        assert texto in pg.inner_text("#lateral")
        nome = pg.inner_text("#lateral h2")
        assert texto in pg.inner_text(f'#tab-mun tr:has(td:text-is("{nome}"))')
        pg.locator(f'path.mun[data-cod="{cod}"]').dispatch_event("pointermove")
        assert texto in pg.inner_text("#tooltip")
    assert pg.eval_on_selector("#tab-mun .tabela-wrap", CABE)


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR], ids=["notebook", "celular"])
def test_um_texto_para_cada_motivo_sem_nivel(mapa, motivos, tamanho):
    motivos({BONFIM: "sem_cobertura", PACARAIMA: "poucos_anos_validos"})
    pg = mapa(tamanho)
    pg.click('[data-medida="alerta"]')  # no celular, a tabela só mostra a coluna da medida escolhida
    _conferir_motivos(pg, ": baixe mais anos para poder comparar)", ": baixar mais anos pode não resolver)")


def test_publicado_nao_manda_baixar_dados(publicado, mapa, motivos):  # noqa: F811
    motivos({BONFIM: "sem_cobertura", PACARAIMA: "poucos_anos_validos"})
    _conferir_motivos(mapa(), ")", ")")


@pytest.mark.parametrize("tamanho", [NOTEBOOK, CELULAR], ids=["notebook", "celular"])
@pytest.mark.parametrize("modo", ["local", "publicado"])
def test_exige_atencao_usa_o_mesmo_texto_do_mapa(navegador, endereco, request, modo, tamanho):  # noqa: F811
    if modo == "publicado":
        request.getfixturevalue("publicado")

    def atencao(rota):
        r = rota.fetch()
        d = r.json()
        d["itens"] = [{**d["itens"][0], "agravo": cod, "estado": "sem_historico", "motivo_historico": motivo}
                      for cod, motivo in (("DENG", "sem_cobertura"), ("ZIKA", "poucos_anos_validos"))]
        rota.fulfill(response=r, body=json.dumps(d))

    ctx = navegador.new_context(viewport=tamanho)
    pg = ctx.new_page()
    pg.route("**/api/atencao*", atencao)
    pg.goto(f"{endereco}/#/atencao")
    pg.wait_for_selector(".atencao-linha", timeout=20000)
    fins = (": baixe mais anos para poder comparar)", ": baixar mais anos pode não resolver)") if modo == "local" else (")", ")")
    for cod, texto in (("DENG", FALTAM + fins[0]), ("ZIKA", POUCOS + fins[1])):
        assert texto in pg.inner_text(f'.atencao-linha[data-agravo="{cod}"]')
    assert sem_rolagem_lateral(pg)
    ctx.close()


@pytest.mark.parametrize(("bonfim", "outros", "trechos"), [
    ("sem_cobertura", "poucos_anos_validos", ("em alguns municípios", "baixe mais anos para poder comparar", "nos outros")),
    ("sem_cobertura", "sem_cobertura", ("pelo menos 5 anos anteriores", "Baixe mais anos para poder comparar")),
    ("poucos_anos_validos", "poucos_anos_validos", ("sobraram menos de 5 anos", "pode não resolver")),
])
def test_aviso_quando_nenhum_municipio_tem_nivel(mapa, motivos, bonfim, outros, trechos):
    cods = servicos.cq.municipios_da_uf(["RR"])["cod6"]
    motivos(dict.fromkeys(cods, outros) | {BONFIM: bonfim}, geral=True)
    aviso = mapa().inner_text("#alerta-indisponivel")
    assert aviso.startswith("Alerta da semana indisponível: ") and all(t in aviso for t in trechos)
    assert "mais anos resolve" not in aviso  # com mais anos, o município pode cair no outro motivo


@pytest.mark.parametrize("bonfim", ["sem_cobertura", "poucos_anos_validos"])
def test_aviso_no_publicado_nao_manda_baixar(publicado, mapa, motivos, bonfim):  # noqa: F811
    cods = servicos.cq.municipios_da_uf(["RR"])["cod6"]
    motivos(dict.fromkeys(cods, "poucos_anos_validos") | {BONFIM: bonfim}, geral=True)
    aviso = mapa().inner_text("#alerta-indisponivel")
    assert "muito mais casos" in aviso and "baixa" not in aviso.lower()
