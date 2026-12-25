"""Filtros favoritos (N24, ISSUE #45), no navegador de verdade: Playwright com o Chrome instalado.

Reaproveita o servidor e o navegador de test_primeira_tela.py (sem Chrome, pula; com CI definida, falha).
"""

import json

import pytest
from test_primeira_tela import CELULAR, NOTEBOOK, abrir, endereco, navegador, sem_rolagem_lateral  # noqa: F401 (fixtures)

FOCO = "document.activeElement.id"
GUARDADOS = 'JSON.parse(localStorage.getItem("favoritos") || "[]")'


def abrir_menu(pg):
    pg.click("#favoritos-btn", timeout=5000)
    assert pg.is_visible("#fav-nome")


def salvar(pg, nome):
    pg.fill("#fav-nome", nome)
    pg.click("#fav-salvar")


def aviso(pg):
    return pg.inner_text("#fav-aviso")


def guardar_e_recarregar(pg, valor):
    """Põe ``valor`` direto no navegador (como um conteúdo antigo ou estragado) e abre o menu na tela recarregada."""
    pg.evaluate("v => localStorage.setItem('favoritos', v)", valor)
    pg.reload()
    pg.wait_for_selector("#kpis .kpi")
    abrir_menu(pg)


def escolher_sexo(pg):
    pg.evaluate('import("/static/js/nucleo/filtros.js").then((f) => f.mudarFiltro({ sexo: ["Feminino"] }))')
    pg.wait_for_function('location.hash.includes("sexo=Feminino")')


def test_salvar_recarregar_e_abrir_em_outra_tela(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    escolher_sexo(pg)
    recorte = pg.evaluate("location.hash").split("?")[1]
    abrir_menu(pg)
    assert " · " in pg.input_value("#fav-nome")  # nome sugerido: agravo, área e período
    salvar(pg, "Só mulheres")
    assert "salvo" in aviso(pg)
    assert pg.evaluate(FOCO) == "fav-salvar"

    pg.goto(pg.url.split("#")[0] + "#/perfil?agravo=ACBI")
    pg.reload()
    pg.wait_for_selector("#favoritos-btn")
    assert "sexo=" not in pg.url
    abrir_menu(pg)
    pg.click('[data-abrir-fav="Só mulheres"]')
    assert pg.evaluate("location.hash") == f"#/perfil?{recorte}"  # os filtros mudam, a tela não
    assert not pg.is_visible("#fav-nome")
    assert pg.evaluate(FOCO) == "favoritos-btn"
    pg.wait_for_function('document.querySelector("#anuncio").textContent.includes("Só mulheres")')


def test_apagar_leva_o_foco_ao_vizinho(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    abrir_menu(pg)
    salvar(pg, "Um")
    salvar(pg, "Dois")
    pg.focus('[data-apagar-fav="Um"]')
    pg.keyboard.press("Enter")
    assert pg.locator("[data-abrir-fav]").all_inner_texts() == ["Dois"]
    assert "apagado" in aviso(pg)
    assert pg.evaluate("document.activeElement.dataset.apagarFav") == "Dois"
    pg.keyboard.press("Enter")
    assert pg.evaluate(FOCO) == "favoritos-btn"
    assert pg.evaluate(GUARDADOS) == []


def test_nome_vazio_ou_repetido_nao_salva(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    abrir_menu(pg)
    salvar(pg, "   ")
    assert "nome" in aviso(pg) and pg.evaluate(GUARDADOS) == []
    assert pg.evaluate(FOCO) == "fav-nome"
    salvar(pg, "Rotina")
    antes = pg.evaluate(GUARDADOS)
    salvar(pg, " Rotina ")
    assert "Já existe" in aviso(pg) and pg.evaluate(GUARDADOS) == antes


def test_gravacao_que_falha_nao_diz_que_salvou(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    abrir_menu(pg)
    salvar(pg, "Fica")
    pg.evaluate('() => { Storage.prototype.setItem = () => { throw new DOMException("cheio", "QuotaExceededError"); }; }')
    salvar(pg, "Não coube")
    assert "Não foi possível salvar" in aviso(pg)
    pg.click('[data-apagar-fav="Fica"]')
    assert "Não foi possível apagar" in aviso(pg)
    assert pg.locator("[data-abrir-fav]").all_inner_texts() == ["Fica"]


@pytest.mark.parametrize("valor", ["{", '"texto"', "{}", "[null, 1, {}, {\"nome\": 1, \"link\": 2}]"])
def test_conteudo_estragado_vira_lista_vazia(abrir, valor):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    guardar_e_recarregar(pg, valor)
    assert pg.locator("[data-abrir-fav]").count() == 0
    salvar(pg, "Novo")
    assert [f["nome"] for f in pg.evaluate(GUARDADOS)] == ["Novo"]


def test_nome_com_html_aparece_como_texto(abrir):  # noqa: F811
    nome = '"><img src=x onerror=alert(1)>'
    pg = abrir("visao-geral", NOTEBOOK)
    guardar_e_recarregar(pg, json.dumps([{"nome": nome, "link": "#/?agravo=ACBI"}]))
    assert pg.locator("#favoritos img").count() == 0
    assert pg.locator("[data-abrir-fav]").all_inner_texts() == [nome]
    pg.click("[data-apagar-fav]")
    assert pg.evaluate(GUARDADOS) == []


def test_recorte_que_nao_existe_mais_abre_com_aviso(abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    guardar_e_recarregar(pg, json.dumps([{"nome": "Antigo", "link": "#/?agravo=ACBI&ini=1999&fim=1999"}]))
    pg.click("[data-abrir-fav]")
    pg.wait_for_function('document.querySelector("#fav-aviso").textContent.includes("Confira os filtros")')
    assert pg.is_visible("#fav-aviso")
    assert pg.evaluate("document.activeElement.dataset.abrirFav") == "Antigo"


def test_abrir_favorito_esquece_o_filtro_do_clique(abrir):  # noqa: F811
    # o favorito tem o mesmo sexo do clique: o "Desfazer" do clique tiraria o sexo do favorito
    pg = abrir("visao-geral", NOTEBOOK)
    guardar_e_recarregar(pg, json.dumps([{"nome": "Mulheres", "link": "#/?agravo=ACBI&local=not&sexo=Feminino"}]))
    pg.evaluate('import("/static/js/nucleo/filtros.js").then((f) => f.filtrarPeloGrafico({ sexo: ["Feminino"] }, "sexo feminino"))')
    pg.wait_for_selector("#desfazer-clique")
    pg.click("[data-abrir-fav]")
    pg.wait_for_function('location.hash.includes("local=not")')
    assert "sexo=Feminino" in pg.url
    assert pg.locator("#desfazer-clique").count() == 0


@pytest.mark.parametrize("largura", [390, 530, 910, 1150, 1366])
def test_menu_cabe_na_tela(abrir, largura):  # noqa: F811
    pg = abrir("visao-geral", {**CELULAR, "width": largura})
    if pg.is_visible(".filtros-resumo"):
        pg.click(".filtros-resumo")
    abrir_menu(pg)
    salvar(pg, "Nome comprido " * 8)
    caixa = pg.locator("#favoritos .suspenso-menu").bounding_box()
    assert caixa["x"] >= 0 and caixa["x"] + caixa["width"] <= largura
    assert sem_rolagem_lateral(pg)


@pytest.fixture
def publicado():
    """Põe o servidor de teste, que roda neste mesmo processo, no modo publicado."""
    from sinan.api import app

    app.state.publico = True  # sem monkeypatch: ao desfazer, ele apaga o atributo em vez de devolver o valor
    yield
    app.state.publico = False


def test_publicado_com_municipio_continua_restrito(publicado, abrir):  # noqa: F811
    pg = abrir("visao-geral", NOTEBOOK)
    assert pg.evaluate("fetch('/api/meta').then((r) => r.json()).then((m) => m.publico)") is True
    mun = pg.locator('#f-mun optgroup[label="Municípios"] option').first.get_attribute("value")
    link = pg.evaluate("location.hash").replace("visao-geral", "") + f"&mun={mun}&semini=1&semfim=2"
    guardar_e_recarregar(pg, json.dumps([{"nome": "Município", "link": link}]))
    with pg.expect_response(lambda r: "/api/visao?" in r.url) as resp:
        pg.click("[data-abrir-fav]")
    assert f"mun={mun}" in resp.value.url and "semini" not in resp.value.url
    assert resp.value.json()["indicadores"].get("obitos") is None
