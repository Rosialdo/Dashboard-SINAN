"""Tabela por unidade notificadora na tela "Qualidade dos dados" (ISSUE #50), no navegador de verdade.

Reaproveita o servidor e o navegador de test_primeira_tela.py (sem Chrome, pula; com CI definida, falha).
"""

import json

import pytest
from test_favoritos_navegador import publicado  # noqa: F401 (fixture)
from test_primeira_tela import CELULAR, NOTEBOOK, abrir, endereco, navegador, sem_rolagem_lateral  # noqa: F401 (fixtures)

PRAZOS = ("notificacao", "digitacao", "investigacao", "encerramento")


def unidade(codigo, municipio, notificacoes, aberto, base=0, no_prazo=0, nome=None):
    prazo = {"base": base, "no_prazo": no_prazo, "pct": round(100 * no_prazo / base, 1) if base else None}
    return {"unidade": codigo, "nome": nome, "municipio": municipio, "notificacoes": notificacoes, "em_aberto_60": aberto,
            **{f"{p}_{c}": v for p in PRAZOS for c, v in prazo.items()}}


UNIDADES = [unidade("0000003", "Boa Vista (RR)", 9, 5, 3, 2), unidade("0000001", "<b>Cantá</b> (RR)", 4, 5, 4, 0),
            unidade(None, None, 2, 0)]


def com_unidades(pg, unidades, anos=()):
    """Redesenha a tela com uma resposta inventada do servidor."""
    def resposta(rota):
        r = rota.fetch()
        rota.fulfill(response=r, body=json.dumps({**r.json(), "unidades": unidades, "anos_sem_classificacao": list(anos)}))
    pg.route("**/api/qualidade*", resposta)
    pg.reload()
    pg.wait_for_selector("#unidades")


def codigos(pg):
    """O código de cada linha (embaixo do nome) ou "Não informado"."""
    return [t.split("CNES ")[-1].strip() for t in pg.locator("#tab-unidades tbody th").all_inner_texts()]


def test_amostra_real_soma_fecha_e_em_aberto_nao_se_aplica(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    pg.wait_for_selector("#tab-unidades table")
    d = pg.evaluate("fetch('/api/qualidade?agravo=ACBI').then((r) => r.json())")
    assert sum(u["notificacoes"] for u in d["unidades"]) == d["notificacoes"]
    # em ACBI toda notificação já é caso: a coluna fica "–" e a ordem é a de notificações
    assert set(pg.locator('#tab-unidades td[data-c="em_aberto_60"]').all_inner_texts()) == {"–"}
    assert pg.get_attribute('#tab-unidades th[data-col="notificacoes"]', "aria-sort") == "descending"
    assert "não se aplica" in pg.inner_text("#unidades")


def test_tabela_base_traco_e_nao_informado(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    com_unidades(pg, UNIDADES, [2005])
    assert codigos(pg) == ["0000003", "0000001", "Não informado"]
    prazo = pg.locator('#tab-unidades td[data-c="encerramento_pct"]').all_inner_texts()
    assert [" ".join(t.split()) for t in prazo] == ["66,7% 2 de 3", "0,0% 0 de 4", "–"]
    assert pg.locator("#tab-unidades tbody b").count() == 0  # texto dos dados nunca vira HTML
    texto = pg.inner_text("#unidades")
    for trecho in ("não onde a pessoa mora", "Nome não disponível", "10 fichas em aberto", "Exige atenção esta semana",
                   "Não entram na conta das fichas em aberto os anos sem classificação final nos arquivos: 2005"):
        assert trecho in texto, trecho


def test_nome_com_o_codigo_a_vista_e_ordem_pelo_nome(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    com_unidades(pg, [unidade("0000003", "Boa Vista (RR)", 9, 5, nome="UBS B"), unidade("0000001", "Cantá (RR)", 4, 4),
                      unidade(None, None, 2, 3), unidade("0000002", "Cantá (RR)", 4, 2, nome="<b>UBS A</b>")])
    linhas = pg.locator("#tab-unidades tbody th").all_inner_texts()
    assert [" ".join(t.split()) for t in linhas] == [
        "UBS B CNES 0000003", "Nome não disponível CNES 0000001", "Não informado", "<b>UBS A</b> CNES 0000002"]
    pg.click('#tab-unidades th[data-col="nome"] button')
    assert codigos(pg) == ["0000002", "0000003", "0000001", "Não informado"]  # sem nome no fim, na ordem padrão
    pg.click('#tab-unidades th[data-col="nome"] button')
    assert codigos(pg) == ["0000003", "0000002", "0000001", "Não informado"]


def test_ordenar_com_teclado_deixa_o_traco_no_fim(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    com_unidades(pg, UNIDADES)
    assert pg.get_attribute('#tab-unidades th[data-col="em_aberto_60"]', "aria-sort") == "descending"
    pg.focus('#tab-unidades th[data-col="encerramento_pct"] button')
    pg.keyboard.press("Enter")
    assert codigos(pg) == ["0000003", "0000001", "Não informado"]
    pg.keyboard.press("Enter")  # o foco continua no título: a segunda vez inverte
    assert codigos(pg) == ["0000001", "0000003", "Não informado"]
    assert pg.locator("#tab-unidades th[aria-sort]").count() == 1
    assert "em ordem crescente" in pg.inner_text("#ordem-unidades")


def test_muitas_unidades_mostra_as_primeiras_e_avisa(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    com_unidades(pg, [unidade(f"{i:07}", "São Paulo (SP)", 1, 1) for i in range(501)])
    assert len(codigos(pg)) == 500
    assert "500 primeiras de 501" in pg.inner_text("#unidades")


@pytest.mark.parametrize("unidades, aviso", [
    (None, "não trazem o código da unidade"), ([], "Nenhuma notificação")])
def test_sem_tabela_explica_e_nao_oferece_exportar(abrir, unidades, aviso):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    com_unidades(pg, unidades)
    assert aviso in pg.inner_text("#unidades")
    assert pg.locator("#tab-unidades, #unidades [data-exportar]").count() == 0


def test_avisa_quando_a_unidade_nao_aparece_inteira(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    pg.wait_for_selector("#tab-unidades table")
    assert "Se você baixou só alguns estados" in pg.inner_text("#unidades")
    for local, aparece in (("res", True), ("not", False)):
        with pg.expect_response(lambda r, x=local: "/api/qualidade" in r.url and "ufs=PR" in r.url and f"local={x}" in r.url):
            pg.evaluate(f"location.hash = '#/qualidade?agravo=ACBI&ufs=PR&local={local}'")
        pg.wait_for_selector("#pagina .rodape")
        texto = pg.inner_text("#unidades")
        assert ("contados pela residência" in texto) is aparece and "Se você baixou" not in texto


def test_no_papel_a_tabela_cabe_na_folha(abrir):  # noqa: F811
    pg = abrir("qualidade", {"width": 703, "height": 1000})  # largura útil do A4 em pé
    com_unidades(pg, [unidade("0000003", "São Luiz do Anauá (RR)", 1234, 123, 1234, 1000)])
    pg.emulate_media(media="print")
    assert pg.evaluate("""() => { const w = document.querySelector('#tab-unidades .tabela-wrap');
      return w.scrollWidth <= w.clientWidth; }""")


def test_exportar_baixa_a_planilha(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    with pg.expect_download() as d:
        pg.click('#unidades [data-exportar="unidades"]')
    assert d.value.suggested_filename.endswith("_unidades.xlsx")


@pytest.mark.parametrize("tema", ["claro", "escuro"])
def test_no_celular_a_tabela_rola_sozinha_com_o_codigo_a_vista(abrir, tema):  # noqa: F811
    pg = abrir("qualidade", CELULAR, tema)
    pg.wait_for_selector("#tab-unidades table")
    assert sem_rolagem_lateral(pg)
    pg.focus("#tab-unidades .tabela-wrap")  # a área que rola recebe foco: as setas funcionam
    assert pg.get_attribute("#tab-unidades .tabela-wrap", "aria-label")
    pg.evaluate("document.querySelector('#tab-unidades .tabela-wrap').scrollLeft = 300")
    area = pg.locator("#tab-unidades .tabela-wrap").bounding_box()
    codigo = pg.locator("#tab-unidades tbody th").first.bounding_box()
    assert abs(codigo["x"] - area["x"]) < 3


@pytest.mark.parametrize("mun", [False, True])
def test_publicado_nao_mostra_nem_menciona(publicado, abrir, mun):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    if mun:
        cod = pg.locator('#f-mun optgroup[label="Municípios"] option').first.get_attribute("value")
        with pg.expect_response(lambda r: "/api/qualidade" in r.url and f"mun={cod}" in r.url):
            pg.evaluate(f"location.hash += '&mun={cod}'")
        pg.wait_for_selector("#pagina .rodape")  # só volta quando a tela com o município está pronta
    assert pg.locator("#kpis .kpi").count() == 4 and pg.locator("#unidades").count() == 0
    assert "unidade" not in pg.inner_text("#pagina").lower() and "CNES" not in pg.inner_text("#pagina")
    pg.evaluate("location.hash = '#/sobre'")
    pg.wait_for_selector("#pagina dl")
    assert "unidade notificadora" not in pg.inner_text("#pagina").lower()


def test_sobre_explica_no_local(abrir):  # noqa: F811
    pg = abrir("qualidade", NOTEBOOK)
    pg.evaluate("location.hash = '#/sobre'")
    pg.wait_for_selector("#pagina dl")
    assert "Por unidade notificadora" in pg.inner_text("#pagina")
