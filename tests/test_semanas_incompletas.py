"""Semanas incompletas da curva semanal (ISSUE #49): as últimas 4 semanas até a data de referência dos dados."""

from datetime import date
from pathlib import Path

import pytest
from starlette.testclient import TestClient
from test_primeira_tela import NOTEBOOK, abrir, endereco, navegador  # noqa: F401 (fixtures)

from sinan import consultas as cq
from sinan import processar
from sinan.api import cache, criar_app, servicos


def _semanas(monkeypatch, data, ini=2020, fim=2026, baixados=range(2018, 2027), gerados=None, **kw):
    """``gerados``: {ano de notificação: data_ftp do arquivo}; sem ela, arquivos sem data."""
    monkeypatch.setattr(servicos, "data_referencia", lambda a: data)
    monkeypatch.setattr(cq, "anos_notificacao_cobertos", lambda a, ufs: list(baixados))
    monkeypatch.setattr(processar, "ler_inventario", lambda: {
        f"DENG_{a}": {"agravo": "DENG", "ano": a, "data_ftp": (gerados or {}).get(a)} for a in baixados})
    return servicos.semanas_incompletas(cq.Filtro("DENG", ini, fim, **kw), ("RR",))


@pytest.mark.parametrize("data, ano, semanas", [
    (date(2026, 11, 5), 2026, [41, 42, 43, 44]),   # quinta: a semana 44 ainda está em curso e entra
    (date(2026, 11, 1), 2026, [41, 42, 43, 44]),   # domingo, primeiro dia da semana 44
    (date(2026, 11, 7), 2026, [41, 42, 43, 44]),   # sábado, último dia
    (date(2026, 11, 8), 2026, [42, 43, 44, 45]),
    (date(2026, 1, 14), 2026, [1, 2]),             # virada: 52 e 53 são de 2025 e não entram
    (date(2026, 1, 28), 2026, [1, 2, 3, 4]),
    (date(2026, 1, 2), 2025, [50, 51, 52, 53]),    # dia de 2026, semana 53 de 2025
    (date(2025, 1, 2), 2025, [1]),                 # 2024 só tem 52 semanas
    (date(2024, 12, 30), 2025, [1]),               # dia de 2024, semana 1 de 2025
])
def test_ultimas_4_semanas_do_ano_da_data_de_referencia(monkeypatch, data, ano, semanas):
    assert _semanas(monkeypatch, data) == {"ano": ano, "semanas": semanas}


def test_ano_fora_do_periodo_nao_tem_faixa(monkeypatch):
    assert _semanas(monkeypatch, date(2026, 11, 5), fim=2025) is None
    assert _semanas(monkeypatch, date(2026, 1, 2), ini=2026) is None  # a semana é de 2025
    assert _semanas(monkeypatch, date(2026, 1, 14), fim=2025) is None


@pytest.mark.parametrize("intervalo, esperado", [
    ((1, 42), [41, 42]), ((43, 53), [43, 44]), ((44, 44), [44]), ((1, 20), None), ((45, 53), None),
])
def test_filtro_de_semanas_corta_a_faixa(monkeypatch, intervalo, esperado):
    r = _semanas(monkeypatch, date(2026, 11, 5), sem_ini=intervalo[0], sem_fim=intervalo[1])
    assert (r and r["semanas"]) == esperado


def test_sem_dados_ou_sem_o_arquivo_do_ano_nao_tem_faixa(monkeypatch):
    assert _semanas(monkeypatch, None) is None
    # a data vem de outra UF: na área do recorte falta o arquivo de 2026, não é atraso
    assert _semanas(monkeypatch, date(2026, 11, 5), baixados=range(2018, 2026)) is None


@pytest.mark.parametrize("data, baixados, tem", [
    (date(2026, 1, 2), [2025], False),        # semana 53 de 2025: parte das fichas está no arquivo de 2026
    (date(2026, 1, 2), [2025, 2026], True),
    (date(2024, 12, 30), [2024], True),       # semana 1 de 2025: até essa data, todas estão no arquivo de 2024
])
def test_na_virada_vale_o_ano_de_notificacao(monkeypatch, data, baixados, tem):
    assert (_semanas(monkeypatch, data, baixados=baixados) is not None) is tem


@pytest.mark.parametrize("gerados, tem", [
    ({2020: "04-10-26 12:09PM"}, False),   # só um ano antigo, já fechado
    ({2020: "02-01-21 08:00AM"}, False),   # em fevereiro as fichas atrasadas já chegaram: falta o arquivo de 2021
    ({2020: "01-31-21 08:00AM"}, True),
    ({2020: "01-10-21 08:00AM"}, True),    # janeiro: o arquivo de 2021 ainda não existe, e dezembro está incompleto
    ({2020: "12-31-20 08:00AM"}, True),
    ({2018: "04-10-26 12:09PM", 2020: "01-10-21 08:00AM"}, True),  # ano antigo baixado de novo não conta
    ({a: "04-10-26 12:09PM" for a in range(2020, 2027)}, False),   # agravo raro: nenhuma notificação depois de 2020
    ({2020: "01-10-21 08:00AM", 2021: "01-10-21 08:00AM"}, True),  # janeiro, com o arquivo de 2021 ainda sem fichas
    ({2020: None}, True),                  # inventário sem data
])
def test_arquivo_gerado_depois_de_janeiro_ja_esta_completo(monkeypatch, gerados, tem):
    r = _semanas(monkeypatch, date(2020, 12, 30), baixados=list(gerados), gerados=gerados)
    assert r == ({"ano": 2020, "semanas": [50, 51, 52, 53]} if tem else None)


@pytest.mark.parametrize("data, gerado, esperado", [
    (date(2026, 11, 5), "11-10-26 09:41AM", {"ano": 2026, "semanas": [41, 42, 43, 44]}),  # ano corrente
    (date(2026, 1, 2), "01-05-26 09:41AM", {"ano": 2025, "semanas": [50, 51, 52, 53]}),   # semana 53: vale o arquivo de 2026
])
def test_ano_corrente_e_semana_53_continuam_marcados(monkeypatch, data, gerado, esperado):
    assert _semanas(monkeypatch, data, gerados={2025: "07-21-26 04:35PM", 2026: gerado}) == esperado


# ------------------------------------------------------------- resposta da API
VISAO = {"agravo": "ACBI", "ini": 2006, "fim": 2006}


@pytest.fixture
def referencia(dados_teste, monkeypatch):
    monkeypatch.setattr(servicos, "data_referencia", lambda a: date(2006, 6, 14))  # semana 24
    cache.limpar()
    yield
    cache.limpar()


@pytest.fixture
def publico(dados_teste, monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", "painel.exemplo.br")
    with TestClient(criar_app(), base_url="https://painel.exemplo.br") as c:
        yield c


def test_api_local_traz_as_semanas(cliente, referencia):
    esperado = {"ano": 2006, "semanas": [21, 22, 23, 24]}
    assert cliente.get("/api/visao", params=VISAO).json()["semanas_incompletas"] == esperado
    mun = cliente.get("/api/mapa", params=VISAO).json()["municipios"][0]["cod6"]
    assert cliente.get("/api/visao", params={**VISAO, "mun": mun}).json()["semanas_incompletas"] == esperado


def test_api_publicada_so_sem_municipio(publico, referencia):
    assert publico.get("/api/visao", params=VISAO).json()["semanas_incompletas"] == \
        {"ano": 2006, "semanas": [21, 22, 23, 24]}
    mun = publico.get("/api/mapa", params=VISAO).json()["municipios"][0]["cod6"]
    d = publico.get("/api/visao", params={**VISAO, "mun": mun}).json()
    assert d["contagens_ocultas"] is True and d["semanas_incompletas"] is None


# ------------------------------------------------------------- tela, no navegador de verdade
def _faixa(pg):
    return pg.evaluate("""() => (document.querySelector('#g-semana').layout.shapes || [])
        .map((s) => [s.x0, s.x1, s.yref, s.layer, s.line.dash])""")


def _abrir_visao(pg, mudar=None, extra=""):
    """Reabre a tela com o endereço ``extra``, trocando campos da resposta de /api/visao por ``mudar``."""
    if mudar:
        def trocar(rota):
            r = rota.fetch()
            rota.fulfill(response=r, json={**r.json(), **mudar})
        pg.route("**/api/visao?*", trocar)
    base = pg.url.split("#")[0]
    pg.goto("about:blank")
    pg.goto(f"{base}#/visao-geral?agravo=ACBI&ini=2006&fim=2006{extra}")
    pg.wait_for_selector("#g-semana-tabela", state="attached", timeout=20000)


@pytest.mark.parametrize("tema", ["claro", "escuro"])
def test_tela_mostra_faixa_legenda_texto_e_tabela(referencia, abrir, tema):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK, tema)
    pg.wait_for_selector("#g-semana-tabela", state="attached")
    assert _faixa(pg) == [[20.5, 24.5, "paper", "below", "dot"]]
    assert "Semanas incompletas (2006)" in pg.inner_text("#leg-semana")
    texto = pg.inner_text("#aviso-incompletas")
    assert "21 a 24 de 2006" in texto and "As últimas semanas costumam" not in texto
    linhas = pg.locator("#g-semana-tabela tbody th").all_text_contents()
    assert [x for x in linhas if "incompleta" in x] == [f"{s} (incompleta em 2006)" for s in range(21, 25)]
    assert "20" in linhas


def test_tela_sem_faixa_mantem_o_aviso_geral(referencia, abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, extra="&semini=1&semfim=20")
    assert _faixa(pg) == [] and "Semanas incompletas" not in pg.inner_text("#leg-semana")
    assert "As últimas semanas costumam estar incompletas" in pg.inner_text("#aviso-incompletas")
    assert "incompleta em" not in pg.locator("#g-semana-tabela").text_content()


@pytest.mark.parametrize("semana", [23, 24], ids=["com casos", "sem nenhum caso"])
def test_tela_com_uma_semana_so(referencia, abrir, semana):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, extra=f"&semini={semana}&semfim={semana}")
    assert _faixa(pg) == [[semana - 0.5, semana + 0.5, "paper", "below", "dot"]]
    assert f"Semana sombreada ({semana} de 2006)" in pg.inner_text("#aviso-incompletas")


def test_semana_em_curso_sem_casos_aparece_na_tabela_sem_dado(referencia, abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, {"semana": [{"ano_epi": 2006, "sem_epi": 20, "casos": 7}], "semanas_encerradas": {"2006": 23}})
    ultima = pg.locator("#g-semana-tabela tbody tr").last
    assert ultima.locator("th").text_content() == "24 (incompleta em 2006)"
    assert ultima.locator("td").text_content() == "–"  # ainda não encerrada: não é zero


def test_semana_encerrada_sem_casos_continua_zero_na_tabela(referencia, abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, {"semana": [{"ano_epi": 2006, "sem_epi": 20, "casos": 7}], "semanas_encerradas": {"2006": 24}})
    ultima = pg.locator("#g-semana-tabela tbody tr").last
    assert ultima.locator("th").text_content() == "24 (incompleta em 2006)"
    assert ultima.locator("td").text_content() == "0"


CANAL_2007 = {"ano": 2007, "ano_coberto": True, "anos": [2001], "excluidos": [],
              "semanas": [{"sem_epi": s, "q1": 1, "mediana": 2, "q3": 3} for s in range(1, 54)]}


def test_faixa_de_ano_escondido_so_com_os_anos_anteriores(referencia, abrir):  # noqa: F811
    # virada do ano: a curva mostra 2007 contra a faixa histórica, e as semanas incompletas são de 2006
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, {"canal": CANAL_2007, "semanas_incompletas": {"ano": 2006, "semanas": [49, 50, 51, 52]}})
    assert _faixa(pg) == [] and "Semanas incompletas" not in pg.inner_text("#leg-semana")
    pg.check("#anos-ant")
    pg.wait_for_function("(document.querySelector('#g-semana').layout.shapes || []).length === 1")
    assert "49 a 52 de 2006" in pg.inner_text("#aviso-incompletas")
    pg.uncheck("#anos-ant")
    pg.wait_for_function("!(document.querySelector('#g-semana').layout.shapes || []).length")
    assert "As últimas semanas costumam" in pg.inner_text("#aviso-incompletas")


VIRADA = {"semana": [{"ano_epi": 2006, "sem_epi": s, "casos": 5} for s in range(1, 53)]
          + [{"ano_epi": 2007, "sem_epi": s, "casos": 5} for s in (1, 2)],
          "semanas_incompletas": {"ano": 2007, "semanas": [1, 2]}}
FIM_DE_2006 = "O fim da linha de 2006 também pode estar incompleto."


def test_virada_do_ano_avisa_do_fim_da_linha_do_ano_anterior(referencia, abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, VIRADA)
    texto = pg.inner_text("#aviso-incompletas")
    assert "1 a 2 de 2007" in texto and texto.endswith(FIM_DE_2006)


@pytest.mark.parametrize("mudar, extra", [
    ({"semanas_incompletas": {"ano": 2007, "semanas": [1, 2, 3, 4]}}, ""),  # as 4 semanas já são do ano novo
    ({}, "&semini=1&semfim=20"),  # o fim de 2006 está fora do filtro
    ({"semana": VIRADA["semana"][-2:]}, ""),  # sem a linha de 2006
], ids=["quatro semanas", "filtro de semanas", "sem o ano anterior"])
def test_sem_virada_nao_fala_do_ano_anterior(referencia, abrir, mudar, extra):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, {**VIRADA, **mudar}, extra)
    texto = pg.inner_text("#aviso-incompletas")
    assert "de 2007" in texto and "2006" not in texto


def test_virada_contra_o_historico_so_com_os_anos_anteriores(referencia, abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, {**VIRADA, "canal": CANAL_2007})
    assert "2006" not in pg.inner_text("#aviso-incompletas")
    pg.check("#anos-ant")
    assert FIM_DE_2006 in pg.inner_text("#aviso-incompletas")


def test_ano_sem_casos_so_tem_faixa_contra_o_historico(referencia, abrir):  # noqa: F811
    faixa = {"ano": 2007, "semanas": [1, 2, 3, 4]}
    pg = abrir("visao-geral", NOTEBOOK)
    _abrir_visao(pg, {"semanas_incompletas": faixa})  # só a linha de 2006: a faixa pareceria ser dela
    assert _faixa(pg) == []
    _abrir_visao(pg, {"semanas_incompletas": faixa, "canal": CANAL_2007})
    assert _faixa(pg) == [[0.5, 4.5, "paper", "below", "dot"]]


def test_imagem_exportada_traz_a_legenda(referencia, abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    pg.wait_for_selector('[data-imagem="g-semana"]:not([hidden])')
    pg.evaluate("""() => { const f = Plotly.toImage;
        Plotly.toImage = (g, o) => f(g, { ...o, format: 'svg' }).then((u) => (window._svg = decodeURIComponent(u))); }""")
    pg.click('[data-imagem="g-semana"]')
    pg.wait_for_function("window._svg")
    svg = pg.evaluate("window._svg")
    assert "Semanas incompletas (2006)" in svg and ">2006<" in svg  # uma linha só: a legenda aparece pela faixa


def test_publicado_com_municipio_nao_mostra_faixa(referencia, abrir):  # noqa: F811
    from sinan.api import app
    app.state.publico = True  # como em test_favoritos_navegador.py
    try:
        pg = abrir("visao-geral", NOTEBOOK)
        assert _faixa(pg) == [[20.5, 24.5, "paper", "below", "dot"]]
        mun = pg.locator('#f-mun optgroup[label="Municípios"] option').first.get_attribute("value")
        base = pg.url.split("#")[0]
        pg.goto("about:blank")
        pg.goto(f"{base}#/visao-geral?agravo=ACBI&ini=2006&fim=2006&mun={mun}")
        pg.wait_for_selector("#g-semana p")
        assert pg.inner_text("#leg-semana") == ""
        assert "sombreada" not in pg.inner_text("#pagina")
    finally:
        app.state.publico = False


def test_sobre_explica_as_semanas_incompletas():
    t = (Path(__file__).parents[1] / "web/js/paginas/sobre.js").read_text(encoding="utf-8")
    assert "<dt>Semanas incompletas</dt>" in t and f"últimas {servicos.SEMANAS_INCOMPLETAS} semanas" in t


# ------------------------------------------------------------- aviso do filtro de semanas (ISSUE #103)
AVISO = '.alerta:has([data-dispensar="semanas"])'


@pytest.mark.parametrize("tema", ["claro", "escuro"])
def test_aviso_so_com_intervalo_de_semanas(referencia, abrir, tema):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK, tema)
    assert pg.locator(AVISO).count() == 0
    _abrir_visao(pg, extra="&semini=1&semfim=52")
    texto = pg.inner_text(AVISO)
    assert "pode ser menor que o do ano inteiro" in texto and "Sobre os dados" in texto
    assert "a semana 53, quando existe, e, em várias doenças, casos da virada do ano" in texto
    # "Exige atenção" não usa o intervalo: o aviso ali estaria errado
    pg.evaluate("location.hash = location.hash.replace('visao-geral', 'atencao')")
    pg.wait_for_function("document.title.startsWith('Exige atenção')")
    assert pg.locator(AVISO).count() == 0


def test_sobre_nao_diz_que_a_virada_do_ano_sai_em_todas_as_doencas():
    t = (Path(__file__).parents[1] / "web/js/paginas/sobre.js").read_text(encoding="utf-8")
    item = t.split("<dt>Filtro de semanas epidemiológicas</dt>")[1].split("</dd>")[0]
    assert "a semana 53, quando existe, e, em várias doenças, casos da virada do ano" in item
    assert "mesmo ano da notificação" not in item  # na dengue, o ano do arquivo é o da semana epidemiológica
