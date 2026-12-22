"""Semanas incompletas da curva semanal (ISSUE #49): as últimas 4 semanas até a data de referência dos dados."""

from datetime import date

import pytest
from starlette.testclient import TestClient

from sinan import consultas as cq
from sinan.api import cache, criar_app, servicos


def _semanas(monkeypatch, data, ini=2020, fim=2026, baixados=range(2018, 2027), **kw):
    monkeypatch.setattr(servicos, "data_referencia", lambda a: data)
    monkeypatch.setattr(cq, "anos_notificacao_cobertos", lambda a, ufs: list(baixados))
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
