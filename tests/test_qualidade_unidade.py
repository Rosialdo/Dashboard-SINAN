"""Prazos e fichas em aberto por unidade notificadora (ISSUE #50): só no modo local. Fichas inventadas."""

from __future__ import annotations

import gzip
import io
from dataclasses import replace
from datetime import date

import openpyxl
import pandas as pd
import pytest
from starlette.testclient import TestClient

from sinan import consultas as cq
from sinan import processar
from sinan.api import cache, criar_app

REF = date(2024, 12, 31)
F = cq.Filtro("DENG", 2024, 2024)
DOMINIO = "painel.exemplo.br"

# (unidade, município da unidade, município de residência, sexo, situação, sintomas, notificação, encerramento)
FICHAS = [
    ("0000003", "140010", "140010", "Feminino", "Em aberto/Ign.", "2024-05-30", "2024-06-01", None),
    ("0000003", "140010", "140020", "Masculino", "Notificado", "2024-05-01", "2024-06-01", "20240610"),
    ("0000001", "140020", "140020", "Feminino", "Em aberto/Ign.", "2024-05-31", "2024-06-01", "20240901"),
    ("0000002", "140010", "140010", "Feminino", "Em aberto/Ign.", "2024-05-31", "2024-06-01", "20240701"),
    ("0000004", "140010", "140010", "Feminino", "Confirmado", "2024-05-31", "2024-06-01", "20240610"),
    ("0000004", "140010", "140010", "Feminino", "Em aberto/Ign.", None, "2024-12-20", None),  # menos de 60 dias
    ("  ", "140010", "140010", "Feminino", "Descartado", "2024-05-31", "2024-06-01", "20240610"),
    (None, "140020", "140010", "Feminino", "Em aberto/Ign.", None, None, None),  # sem nenhuma data
]


def _gravar(fichas, ano=2024, agravo="DENG", **extras):
    t = pd.DataFrame(fichas, columns=["ID_UNIDADE", "mun_not", "mun_res", "sexo", "situacao", "data_sintomas",
                                      "data_notificacao", "DT_ENCERRA"])
    for c in ("data_sintomas", "data_notificacao"):
        t[c] = pd.to_datetime(t[c])
    t["DT_SIN_PRI"] = t["data_sintomas"].dt.strftime("%Y%m%d")
    t["DT_NOTIFIC"] = t["data_notificacao"].dt.strftime("%Y%m%d")
    t = t.assign(ano=ano, uf_res="RR", uf_not="RR", faixa_etaria="20-29", CLASSI_FIN="8",
                 confirmado=t["situacao"] == "Confirmado", sem_epi=22, ano_epi=ano)
    t = t.assign(**extras).drop(columns=[c for c, v in extras.items() if v is None])
    pasta = processar.PASTA_PARQUET / agravo
    pasta.mkdir(parents=True, exist_ok=True)
    t.to_parquet(pasta / f"{agravo}_{ano}.parquet")
    cache.limpar()


@pytest.fixture
def dados_unidade(dados_srag):
    _gravar(FICHAS)


def _linhas(f=F, ref=REF):
    return cq.qualidade_por_unidade(f, ref)


def _confere_soma(f):
    """A soma das unidades é o que os quadros da tela mostram, e a mesma conta de "Exige atenção"."""
    q, un = cq.qualidade(f, REF), cq.qualidade_por_unidade(f, REF)
    assert sum(u["notificacoes"] for u in un) == q["notificacoes"]
    for p in q["prazos"]:
        if p["disponivel"]:
            assert sum(u[f"{p['id']}_base"] for u in un) == p["base"], p["id"]
            assert sum(u[f"{p['id']}_no_prazo"] for u in un) == p["no_prazo"], p["id"]
    assert sum(u["em_aberto_60"] for u in un) == cq.em_aberto_60(f, REF)
    return un


def test_soma_das_unidades_fecha_com_os_quadros(dados_unidade):
    un = _confere_soma(F)
    assert sum(u["notificacoes"] for u in un) == len(FICHAS)
    assert sum(u["em_aberto_60"] for u in un) == 4


def test_ordem_com_desempate(dados_unidade):
    # em aberto, depois notificações, depois o código: 0000001 e 0000002 empatam nos dois primeiros
    assert [(u["unidade"], u["em_aberto_60"], u["notificacoes"]) for u in _linhas()] == [
        ("0000003", 2, 2), ("0000001", 1, 1), ("0000002", 1, 1), ("0000004", 0, 2), (None, 0, 2)]


def test_unidade_em_branco_numa_linha_so(dados_unidade):
    # espaços e vazio, em municípios diferentes: uma linha, sem dizer um município
    sem = [u for u in _linhas() if u["unidade"] is None]
    assert len(sem) == 1 and sem[0]["notificacoes"] == 2 and sem[0]["mun_not"] is None


@pytest.mark.parametrize("notificada, aberta", [("2024-11-01", 0), ("2024-10-31", 1)], ids=["60 dias", "61 dias"])
def test_em_aberto_so_depois_de_60_dias(dados_srag, notificada, aberta):
    _gravar([("0000001", "140010", "140010", "Feminino", "Em aberto/Ign.", notificada, notificada, None)])
    assert cq.em_aberto_60(F, REF) == aberta
    assert [u["em_aberto_60"] for u in _linhas()] == [aberta]


def test_prazo_sem_ficha_avaliavel_nao_e_zero(dados_unidade):
    un = {u["unidade"]: u for u in _linhas()}
    assert un["0000003"]["notificacao_pct"] == 50.0 and un["0000003"]["notificacao_base"] == 2
    assert un["0000003"]["encerramento_base"] == 2  # sem data de encerramento há mais de 60 dias: fora do prazo
    assert un["0000001"]["encerramento_pct"] == 0.0  # avaliável e fora do prazo é zero de verdade
    assert un["0000001"]["investigacao_pct"] is None  # o arquivo não tem DT_INVEST
    _gravar(FICHAS[-1:])
    assert _linhas()[0]["notificacao_pct"] is None and _linhas()[0]["notificacao_base"] == 0


@pytest.mark.parametrize("filtro, notificacoes", [
    ({"municipios": ("140020",)}, 2), ({"municipios": ("140020",), "por_residencia": False}, 2),
    ({"sexo": ("Masculino",)}, 1), ({"ufs": ("AM",)}, 0), ({"faixas": ("30-39",)}, 0),
    ({"sem_ini": 1, "sem_fim": 21}, 0), ({"contagem": "todas"}, 8), ({"ano_ini": 2025, "ano_fim": 2025}, 0)])
def test_filtros_valem_e_a_soma_continua_fechando(dados_unidade, filtro, notificacoes):
    f = replace(F, **filtro)
    un = _linhas(f)
    assert sum(u["notificacoes"] for u in un) == notificacoes
    if classificavel := cq.classificacao_disponivel("DENG", f.ano_ini, f.ano_fim):
        _confere_soma(f)
    assert classificavel or un == []


def test_mesma_unidade_em_dois_municipios_nao_esconde_nenhum(dados_srag):
    _gravar([FICHAS[0], ("0000003", "140020", *FICHAS[0][2:])])
    assert [(u["unidade"], u["mun_not"]) for u in _linhas()] == [("0000003", "140010"), ("0000003", "140020")]


def test_agravo_sem_classificacao_final(dados_srag):
    _gravar(FICHAS, CLASSI_FIN=None)
    un = _linhas()
    assert {u["em_aberto_60"] for u in un} == {None}  # não se aplica: não é zero
    assert [u["notificacoes"] for u in un] == [2, 2, 2, 1, 1]
    assert [u["unidade"] for u in un] == ["0000003", "0000004", None, "0000001", "0000002"]


def test_ano_sem_classi_fin_fica_fora_so_do_em_aberto(dados_unidade):
    _gravar(FICHAS[:1], ano=2023, CLASSI_FIN=None)
    un = _confere_soma(replace(F, ano_ini=2023))
    assert un[0]["unidade"] == "0000003" and un[0]["notificacoes"] == 3 and un[0]["em_aberto_60"] == 2


def test_arquivos_sem_a_coluna_da_unidade(dados_unidade):
    _gravar(FICHAS[:1], ano=2023, ID_UNIDADE=None)
    un = _confere_soma(replace(F, ano_ini=2023))  # só um dos anos sem a coluna: vai para "Não informado"
    assert next(u for u in un if u["unidade"] is None)["notificacoes"] == 3
    _gravar(FICHAS, ID_UNIDADE=None)
    assert _linhas() is None


# ------------------------------------------------------------------ rotas
@pytest.fixture
def publico(dados_unidade, monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", DOMINIO)
    with TestClient(criar_app(), base_url=f"https://{DOMINIO}") as c:
        yield c


@pytest.fixture
def local(dados_unidade, monkeypatch):
    monkeypatch.delenv("SINAN_MODO", raising=False)
    with TestClient(criar_app(), base_url="http://localhost:8501") as c:
        yield c


def test_local_entrega_por_unidade_com_o_nome_do_municipio(local):
    un = local.get("/api/qualidade?agravo=DENG").json()["unidades"]
    assert un[0]["unidade"] == "0000003" and un[0]["municipio"] == "Boa Vista (RR)"
    assert next(u for u in un if u["unidade"] is None)["municipio"] is None
    assert len(local.get("/api/qualidade?agravo=DENG&mun=140020").json()["unidades"]) == 2


HGR = ("2319659", *FICHAS[0][1:])  # código real do CNES: Hospital Geral de Roraima


def test_nome_da_unidade_pelo_cnes_sem_perder_codigo_desconhecido(local):
    _gravar([HGR, *FICHAS])
    un = {u["unidade"]: u["nome"] for u in local.get("/api/qualidade?agravo=DENG").json()["unidades"]}
    assert un == {"2319659": "HOSPITAL GERAL DE RORAIMA HGR", "0000001": None, "0000002": None, "0000003": None,
                  "0000004": None, None: None}
    r = local.get("/api/exportar?agravo=DENG&formato=unidades")
    t = pd.read_excel(io.BytesIO(r.content), dtype=str, keep_default_na=False)
    nomes = dict(zip(t.iloc[:, 0], t["Nome da unidade"], strict=True))
    assert nomes["2319659"] == "HOSPITAL GERAL DE RORAIMA HGR"
    assert nomes["0000001"] == "Nome não disponível" and nomes["Não informado"] == "Não informado"


@pytest.mark.parametrize("mun", ["", "&mun=140010"])
def test_publicado_nem_le_os_nomes_das_unidades(dados_unidade, publico, monkeypatch, mun):
    _gravar([HGR, *FICHAS])
    monkeypatch.setattr(cq, "nomes_unidades", lambda _: pytest.fail("o publicado não pode ler os nomes"))
    for rota, codigo in (("qualidade?", 200), ("exportar?formato=unidades&", 403)):
        r = publico.get(f"/api/{rota}agravo=DENG{mun}")
        assert r.status_code == codigo and "2319659" not in r.text and "HOSPITAL" not in r.text


@pytest.mark.parametrize("conteudo", [None, b"", b"isto nao e gzip", gzip.compress(b"cnes,nome\n2319659,HOSPITAL\n" * 9)[:-20],
                                      gzip.compress(b"outra,tabela\n1,2\n"), gzip.compress(b"cnes,nome\n2319659,\xff\xfe\n")],
                         ids=["ausente", "vazio", "sem_gzip", "cortado", "outras_colunas", "texto_invalido"])
def test_tabela_de_nomes_com_problema_nao_derruba_a_tela(local, monkeypatch, tmp_path, conteudo):
    _gravar([HGR, *FICHAS])
    esperado = local.get("/api/qualidade?agravo=DENG").json()
    arquivo = tmp_path / "unidades_cnes.csv.gz"
    if conteudo is not None:
        arquivo.write_bytes(conteudo)
    monkeypatch.setattr(cq, "ARQ_UNIDADES", arquivo)
    r = local.get("/api/qualidade?agravo=DENG")
    assert r.status_code == 200
    assert r.json() == {**esperado, "unidades": [{**u, "nome": None} for u in esperado["unidades"]]}  # só os nomes somem
    r = local.get("/api/exportar?agravo=DENG&formato=unidades")
    t = pd.read_excel(io.BytesIO(r.content), dtype=str)
    assert r.status_code == 200 and "2319659" in set(t.iloc[:, 0])
    assert set(t["Nome da unidade"]) == {"Nome não disponível", "Não informado"}


def test_local_diz_os_anos_do_periodo_sem_classificacao(local):
    _gravar(FICHAS[:1], ano=2023, CLASSI_FIN=None)
    assert local.get("/api/qualidade?agravo=DENG&ini=2023").json()["anos_sem_classificacao"] == [2023]
    assert local.get("/api/qualidade?agravo=DENG&ini=2024").json()["anos_sem_classificacao"] == []


def test_local_exporta_planilha_por_unidade(local):
    r = local.get("/api/exportar?agravo=DENG&formato=unidades")
    assert r.status_code == 200 and "_unidades.xlsx" in r.headers["content-disposition"]
    t = pd.read_excel(io.BytesIO(r.content), dtype=object)
    assert list(t.columns[:5]) == ["Unidade notificadora (código CNES)", "Nome da unidade", "Município da unidade",
                                   "Fichas em aberto há mais de 60 dias", "Notificações"]
    # o código é texto: os zeros à esquerda ficam
    assert list(t.iloc[0, :8]) == ["0000003", "Nome não disponível", "Boa Vista (RR)", 2, 2, 1, 2, 50]
    assert t.iloc[-1, 0] == "Não informado" and len(t) == 5
    assert t["Investigação no prazo (%)"].isna().all()  # prazo indisponível fica vazio, não zero


def test_planilha_com_codigo_malformado(local):
    codigos = ["=1+1", "#N/A", "00\x0012\x1f3", "0000003"]
    _gravar([(c, "=9\x01", *FICHAS[0][2:]) for c in codigos])
    r = local.get("/api/exportar?agravo=DENG&formato=unidades")
    assert r.status_code == 200
    linhas = list(openpyxl.load_workbook(io.BytesIO(r.content)).active.iter_rows(min_row=2, max_col=5))
    assert {x[0].value for x in linhas} == {"=1+1", "#N/A", "00123", "0000003"}
    assert {x[2].value for x in linhas} == {"=9"}  # município desconhecido também sai como veio
    assert {c.data_type for x in linhas for c in x[:3]} == {"s"}  # texto, nunca fórmula nem erro
    assert {c.data_type for x in linhas for c in x[3:]} == {"n"}


def test_exportar_sem_codigo_de_unidade_explica(local):
    _gravar(FICHAS, ID_UNIDADE=None)
    r = local.get("/api/exportar?agravo=DENG&formato=unidades")
    assert r.status_code == 400 and "código da unidade" in r.json()["erro"]


@pytest.mark.parametrize("mun", ["", "&mun=140010"])
def test_publico_nao_entrega_nada_por_unidade(publico, mun):
    r = publico.get(f"/api/qualidade?agravo=DENG{mun}")
    assert r.status_code == 200 and set(r.json()) == {"notificacoes", "referencia", "prazos"}
    assert "0000003" not in r.text and "unidade" not in r.text
    r = publico.get(f"/api/exportar?agravo=DENG&formato=unidades{mun}")
    assert r.status_code == 403 and "0000003" not in r.text
