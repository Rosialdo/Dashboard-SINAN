"""Tabulação cruzada (N19, ISSUE #48), com fichas inventadas."""

import io
import json
from dataclasses import replace

import pandas as pd
import pytest
from starlette.testclient import TestClient

from sinan import agravos as cat
from sinan import config, processar, tabnet
from sinan import consultas as cq
from sinan.api import app, cache, criar_app
from sinan.api.rotas import tabulacao

BOA_VISTA, ALTO_ALEGRE, AMAJARI = "140010", "140005", "140002"
FICHAS = [  # (município, notificado em, sintomas, idade, classificação, evolução, sexo)
    (BOA_VISTA, BOA_VISTA, "20240108", "4030", "10", "1", "F"),
    (BOA_VISTA, BOA_VISTA, "20240108", "4030", "10", "2", "M"),
    (BOA_VISTA, BOA_VISTA, "20240115", "4003", "10", None, "F"),
    (ALTO_ALEGRE, BOA_VISTA, "20240304", "4003", "10", "9", "F"),
    (ALTO_ALEGRE, BOA_VISTA, "20240304", "4085", "5", "1", "M"),
    (AMAJARI, AMAJARI, "20240304", None, None, "7", "F"),  # sem idade; evolução fora da tabela oficial
    (None, BOA_VISTA, "20240304", "4012", "10", "1", "I"),
]


@pytest.fixture
def pasta(dados_srag):
    """Dengue de RR em 2024, na pasta própria e vazia de ``dados_srag``."""
    destino = dados_srag / "parquet" / "DENG"
    destino.mkdir(parents=True)
    mun, notif, sint, idade, classi, evol, sexo = zip(*FICHAS, strict=True)
    fichas = pd.DataFrame({
        "DT_NOTIFIC": ["20240310"] * len(FICHAS), "DT_SIN_PRI": sint, "SG_UF": "14", "SG_UF_NOT": "14",
        "ID_MN_RESI": mun, "ID_MUNICIP": notif, "NU_IDADE_N": idade, "CLASSI_FIN": classi, "EVOLUCAO": evol,
        "CS_SEXO": sexo})
    derivadas = processar.derivar(fichas, cat.obter("DENG"), 2024)
    pd.concat([fichas, derivadas], axis=1).to_parquet(destino / "DENG_2024.parquet")
    (dados_srag / "configuracao.json").write_text(
        json.dumps({**config.CONFIG_PADRAO, "ufs": ["RR"], "agravos": ["DENG"], "anos": [2024]}), encoding="utf-8")
    cache.limpar()
    return dados_srag


@pytest.fixture
def cli(pasta):
    with TestClient(app, base_url="http://localhost:8501") as c:
        yield c


def pedir(cli, linha, coluna, extra="contagem=todas", rota="tabulacao"):
    return cli.get(f"/api/{rota}?agravo=DENG&linha={linha}&coluna={coluna}&{extra}")


def campo(cli, nome):
    return next(v["id"] for v in cli.get("/api/variaveis?agravo=DENG").json() if v["campo"] == nome)


def celulas(d):
    return {(r["rotulo"], c): n for r in d["linhas"] for c, n in zip(d["colunas"], r["casos"], strict=True) if n}


def test_municipio_por_semana(cli):
    d = pedir(cli, "mun", "semana").json()
    assert (d["linha"], d["coluna"]) == ("Município de residência", "Semana epidemiológica")
    assert d["colunas"] == ["2", "3", "10"]  # ordem de número, não de texto
    # ordem alfabética sem contar acento; ficha sem município não some
    assert [r["rotulo"] for r in d["linhas"]] == ["Alto Alegre (RR)", "Amajari (RR)", "Boa Vista (RR)", "Não informado"]
    assert celulas(d) == {("Boa Vista (RR)", "2"): 2, ("Boa Vista (RR)", "3"): 1, ("Alto Alegre (RR)", "10"): 2,
                          ("Amajari (RR)", "10"): 1, ("Não informado", "10"): 1}
    assert [r["total"] for r in d["linhas"]] == [2, 1, 3, 1]
    assert d["totais"] == [2, 1, 4] and d["total"] == 7


def test_municipio_segue_o_contar_por(cli):
    d = pedir(cli, "mun", "semana", "contagem=todas&local=not").json()
    assert d["linha"] == "Município de notificação"
    assert {r["rotulo"]: r["total"] for r in d["linhas"]} == {"Amajari (RR)": 1, "Boa Vista (RR)": 6}


def test_faixa_por_evolucao_na_ordem_oficial(cli):
    d = pedir(cli, "faixa", campo(cli, "EVOLUCAO")).json()
    # "1-4" viraria 1º de abril no Excel
    assert [r["rotulo"] for r in d["linhas"]] == ["1 a 4", "10 a 14", "30 a 39", "80+", "Não informado"]
    # ordem do arquivo do TabNet; código fora dele depois; "Não informado" (vazio e ignorado somados) por último
    assert d["colunas"] == ["Cura", "Óbito pelo agravo notificado", "Código 7", "Não informado"]
    assert d["totais"] == [3, 1, 1, 2]


@pytest.mark.parametrize("extra", ["contagem=confirmados", "contagem=provaveis", "contagem=todas",
                                   "contagem=todas&sexo=Feminino", f"contagem=todas&mun={BOA_VISTA}",
                                   "contagem=todas&semini=3&semfim=10", "contagem=todas&faixa=1-4,80%2B",
                                   "contagem=todas&local=not&ufs=RR"])
def test_totais_fecham_com_o_painel(cli, extra):
    for linha, coluna in (("mun", "semana"), ("faixa", campo(cli, "EVOLUCAO")), (campo(cli, "CS_SEXO"), "mun")):
        d = pedir(cli, linha, coluna, extra).json()
        painel = cli.get(f"/api/visao?agravo=DENG&{extra}").json()["indicadores"]["casos"]
        assert d["total"] == painel == sum(d["totais"]) == sum(r["total"] for r in d["linhas"]) > 0
        assert [sum(r["casos"]) for r in d["linhas"]] == [r["total"] for r in d["linhas"]]
        assert [sum(c) for c in zip(*(r["casos"] for r in d["linhas"]), strict=True)] == d["totais"]


def test_duas_faixas_etarias_do_mesmo_campo(cli):
    # faixas do TabNet sobre a mesma coluna da ficha; "1-4" também não pode virar data
    padrao, dez_em_dez = [v["id"] for v in cli.get("/api/variaveis?agravo=DENG").json()
                          if v["nome"] in ("Faixa etária (padrão SINAN)", "Faixa etária (de 10 em 10 anos)")]
    d = pedir(cli, padrao, dez_em_dez).json()
    assert d["total"] == 7 and d["linhas"][0]["rotulo"] == "1 a 4" and d["linhas"][0]["total"] == 2
    assert d["linhas"][-1]["rotulo"] == d["colunas"][-1] == "Não informado"


def test_mesma_resposta_sempre(cli):
    assert len({pedir(cli, "mun", campo(cli, "EVOLUCAO")).text for _ in range(5)}) == 1


def test_toda_variavel_da_ficha_cruza(cli):
    lista = cli.get("/api/variaveis?agravo=DENG").json()
    assert len(lista) > 5
    for v in lista:
        d = pedir(cli, v["id"], "semana").json()
        assert d["linha"] == v["nome"] and d["total"] == 7, v


@pytest.mark.parametrize("linha,coluna", [("mun", "mun"), ("xyz", "mun"), ("mun", "9999"), ("-1", "mun"), ("²", "mun"),
                                          ("mun; DROP", "faixa"), ("", "mun")])
def test_variavel_invalida(cli, linha, coluna):
    for rota in ("tabulacao", "tabulacao/exportar"):
        r = pedir(cli, linha, coluna, rota=rota)
        assert r.status_code == 400 and "variáve" in r.json()["erro"]


def test_coluna_invalida_nao_chega_ao_sql(pasta):
    with pytest.raises(ValueError):
        cq.cruzamento(cq.Filtro("DENG", 2024, 2024), 'x" FROM y --', "sexo")


@pytest.mark.parametrize("limite,valor", [("LIMITE_COLUNAS", 2), ("LIMITE_CELULAS", 11)])
def test_limite_de_tamanho(cli, monkeypatch, limite, valor):
    assert pedir(cli, "mun", "semana").status_code == 200  # 4 linhas x 3 colunas
    monkeypatch.setattr(tabulacao, limite, valor)
    for rota in ("tabulacao", "tabulacao/exportar"):
        r = pedir(cli, "mun", "semana", rota=rota)
        assert r.status_code == 400
        assert "4 linhas" in r.json()["erro"] and "3 colunas" in r.json()["erro"] and "filtre" in r.json()["erro"]
        assert "50000" not in r.json()["erro"]


def test_limite_comporta_municipio_por_semana_de_minas_gerais():
    assert 854 * 54 <= tabulacao.LIMITE_CELULAS and tabulacao.LIMITE_COLUNAS >= 54


def test_nenhum_caso(cli):
    d = pedir(cli, "mun", "semana", "contagem=todas&mun=140045").json()
    assert (d["linhas"], d["colunas"], d["totais"], d["total"]) == ([], [], [], 0)


def test_exporta_a_tabela_mostrada(cli):
    d = pedir(cli, "mun", "semana").json()
    r = pedir(cli, "mun", "semana", rota="tabulacao/exportar")
    assert 'filename="sinan_DENG_2024-2024_tabulacao.csv"' in r.headers["content-disposition"]
    assert r.content.startswith(b"\xef\xbb\xbf")
    t = pd.read_csv(io.BytesIO(r.content), sep=";", encoding="utf-8-sig")
    assert list(t.columns) == ["Município de residência / Semana epidemiológica (cada semana soma os anos do período)",
                               *d["colunas"], "Total"]
    assert t.iloc[:, 0].tolist() == [*(x["rotulo"] for x in d["linhas"]), "Total"]
    assert t.iloc[:-1, 1:].values.tolist() == [[*x["casos"], x["total"]] for x in d["linhas"]]
    assert t.iloc[-1, 1:].tolist() == [*d["totais"], d["total"]]


def test_csv_so_avisa_da_semana_quando_ela_esta_na_tabela(cli):
    def titulo(linha, coluna):
        return pedir(cli, linha, coluna, rota="tabulacao/exportar").content.decode("utf-8-sig").split(";")[0]
    assert titulo("semana", "faixa") == "Semana epidemiológica (cada semana soma os anos do período) / Faixa etária"
    assert titulo("mun", "faixa") == "Município de residência / Faixa etária"


@pytest.mark.parametrize("cnv, codigos, na_tela, no_csv", [
    ("fxdose.cnv", ["3", "3"], ["= 15"], ["'= 15"]),  # dose da leishmaniose
    ("cruzes.cnv", ["3", "4"], ["+", "++"], ["'+", "'++"]),  # parasitemia da malária
])
def test_csv_nao_deixa_o_excel_ler_rotulo_como_formula(cli, monkeypatch, cnv, codigos, na_tela, no_csv):
    conv = tabnet.ler_cnv(cnv)
    monkeypatch.setattr(tabulacao, "_eixo", lambda f, id_: (id_, id_, conv.mapear, conv.rotulos))
    monkeypatch.setattr(cq, "cruzamento", lambda *_: pd.DataFrame({"linha": codigos, "coluna": codigos, "casos": [2, 3]}))
    d = pedir(cli, "a", "b").json()
    assert d["colunas"] == [x["rotulo"] for x in d["linhas"]] == na_tela
    t = pd.read_csv(io.BytesIO(pedir(cli, "a", "b", rota="tabulacao/exportar").content), sep=";", encoding="utf-8-sig")
    assert list(t.columns) == ["a / b", *no_csv, "Total"]
    assert t.iloc[:, 0].tolist() == [*no_csv, "Total"] and t.iloc[-1, -1] == 5


def test_agravo_sem_tabela_de_rotulos(cliente_local_com_srag):
    d = cliente_local_com_srag.get("/api/tabulacao?agravo=SRAG&linha=semana&coluna=faixa&contagem=todas").json()
    assert d["total"] == cq.total_registros(replace(cq.Filtro("SRAG", 2026, 2026), contagem="todas")) > 0


def test_publicado_nao_tem_as_rotas(pasta, monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", "painel.exemplo.br")
    with TestClient(criar_app(), base_url="https://painel.exemplo.br") as c:
        assert c.get("/api/visao?agravo=DENG").status_code == 200
        for rota in ("tabulacao", "tabulacao/exportar"):
            assert pedir(c, "semana", "faixa", rota=rota).status_code == 404
        assert "tabulacao" in c.get("/api/meta").json()["telas_ocultas"]
