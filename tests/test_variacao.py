"""Variação em relação ao mesmo período do ano anterior (N11)."""

from datetime import date

import pandas as pd
import pytest

from sinan import consultas as cq
from sinan.api import cache, servicos


def _sintetico(tmp_path, monkeypatch, linhas):
    """Parquet de DENG sem dado real: linhas = (ano, ano_epi, sem_epi, confirmado, obito)."""
    from conftest import _redirecionar

    _redirecionar(monkeypatch, tmp_path)
    cache.limpar()
    (tmp_path / "parquet" / "DENG").mkdir(parents=True)
    df = pd.DataFrame({
        "ano": [a for a, *_ in linhas], "ano_epi": [e for _, e, *_ in linhas],
        "sem_epi": [s for _, _, s, *_ in linhas], "confirmado": [c for *_, c, _ in linhas],
        "obito": [o for *_, o in linhas], "situacao": "Confirmado", "uf_res": "RR", "mun_res": "140010",
        "sexo": "Feminino", "faixa_etaria": "20-29", "data_notificacao": pd.Timestamp("2024-01-10"),
    })
    for ano, parte in df.groupby("ano"):  # um arquivo por ano, como o processamento grava
        parte.to_parquet(tmp_path / "parquet" / "DENG" / f"DENG_{ano}.parquet")


@pytest.fixture
def cenario(tmp_path, monkeypatch):
    """Grava as linhas e fixa a data de referência e os anos baixados."""
    def montar(linhas, data, cobertos):
        _sintetico(tmp_path, monkeypatch, linhas)
        monkeypatch.setattr(servicos, "data_referencia", lambda agravo: data)
        monkeypatch.setattr(servicos.cq, "anos_notificacao_cobertos", lambda agravo, ufs: cobertos)
        return servicos.variacao_ano_anterior(cq.Filtro("DENG", 2019, 2024), ("RR",))
    yield montar
    cache.limpar()


def _n(ano, ano_epi, sem, n, confirmado=True, obito=False):
    return [(ano, ano_epi, sem, confirmado, obito)] * n


def test_totais_ate_semana_corta_e_separa_anos(tmp_path, monkeypatch):
    _sintetico(tmp_path, monkeypatch, [(2023, 2023, 5, True, False), (2023, 2023, 30, True, False),
                                       (2024, 2024, 5, True, True), (2024, 2024, 6, False, False)])
    df = cq.totais_ate_semana(cq.Filtro("DENG", 2023, 2025, contagem="confirmados"), (2023, 2024), 20)
    assert df.to_dict("records") == [
        {"ano_epi": 2023, "notificacoes": 1, "confirmados": 1, "obitos": 0},
        {"ano_epi": 2024, "notificacoes": 2, "confirmados": 1, "obitos": 1}]


def test_totais_ate_semana_conta_dezembro_notificado_em_janeiro(tmp_path, monkeypatch):
    _sintetico(tmp_path, monkeypatch, [(2024, 2023, 52, True, False), (2023, 2023, 10, True, False)])
    df = cq.totais_ate_semana(cq.Filtro("DENG", 2022, 2024), (2022, 2023), 53)
    assert df.to_dict("records") == [{"ano_epi": 2023, "notificacoes": 2, "confirmados": 2, "obitos": 0}]


def test_corta_o_ano_anterior_na_semana_de_referencia(cenario):
    v = cenario(_n(2023, 2023, 10, 4) + _n(2023, 2023, 40, 50) + _n(2024, 2024, 10, 6),
                date(2024, 5, 25), [2023, 2024])
    assert v["ano"] == 2024 and v["ano_anterior"] == 2023 and v["semana"] == 20
    assert v["notificacoes"] == 50.0  # 6 contra 4, não 6 contra 54
    assert v["confirmados"] == 50.0


def test_ano_fechado_compara_o_ano_inteiro(cenario):
    v = cenario(_n(2023, 2023, 40, 4) + _n(2024, 2024, 50, 2), date(2025, 3, 1), [2023, 2024, 2025])
    assert v["semana"] == 53 and v["notificacoes"] == -50.0


def test_ano_fechado_sem_ano_seguinte_baixado_nao_ha_variacao(cenario):
    assert cenario(_n(2023, 2023, 40, 4) + _n(2024, 2024, 50, 2), date(2025, 3, 1), [2023, 2024]) is None


def test_sem_ano_anterior_baixado_nao_ha_variacao(cenario):
    assert cenario(_n(2024, 2024, 10, 6), date(2024, 5, 25), [2024]) is None


def test_semana_de_referencia_nao_baixada_nao_ha_variacao(tmp_path, monkeypatch):
    linhas = _n(2024, 2024, 10, 4) + _n(2025, 2025, 10, 6)
    _sintetico(tmp_path, monkeypatch, linhas)
    monkeypatch.setattr(servicos, "data_referencia", lambda agravo: date(2026, 1, 2))  # semana 2025/52
    f = cq.Filtro("DENG", 2020, 2025)
    monkeypatch.setattr(servicos.cq, "anos_notificacao_cobertos", lambda agravo, ufs: [2024, 2025])
    assert servicos.variacao_ano_anterior(f, ("RR",)) is None  # fichas da semana chegam no arquivo de 2026
    monkeypatch.setattr(servicos.cq, "anos_notificacao_cobertos", lambda agravo, ufs: [2024, 2025, 2026])
    assert servicos.variacao_ano_anterior(f, ("RR",))["semana"] == 52


def test_semana_de_referencia_antes_do_ano_nao_ha_variacao(cenario):
    assert cenario(_n(2023, 2023, 10, 4), date(2024, 1, 3), [2023, 2024]) is None


def test_sem_data_de_referencia_nao_ha_variacao(cenario):
    assert cenario(_n(2023, 2023, 10, 4), None, [2023, 2024]) is None


def test_anterior_zero_vira_none(cenario):
    v = cenario(_n(2023, 2023, 10, 4) + _n(2024, 2024, 10, 2, obito=True), date(2024, 5, 25), [2023, 2024])
    assert v["obitos"] is None and v["notificacoes"] == -50.0


def test_ano_sem_fichas_conta_zero(cenario):
    v = cenario(_n(2023, 2023, 10, 4) + _n(2024, 2024, 30, 1), date(2024, 5, 25), [2023, 2024])
    assert v["notificacoes"] == -100.0


def test_sem_sensiveis_tira_a_variacao():
    ind = {"obitos": 1, "letalidade": 1.0, "hospitalizados": 0, "hosp_informado": 0,
           "variacao": {"ano": 2024, "ano_anterior": 2023, "semana": 20,
                        "notificacoes": 10.0, "confirmados": 5.0, "obitos": 50.0}}
    assert servicos.sem_sensiveis(ind)["variacao"] is None
    assert ind["variacao"]["obitos"] == 50.0  # não altera o dicionário original


def test_data_referencia_fica_no_cache(tmp_path, monkeypatch):
    _sintetico(tmp_path, monkeypatch, _n(2024, 2024, 10, 1))
    chamadas = []
    monkeypatch.setattr(servicos, "data_dos_arquivos", lambda agravo: None)
    monkeypatch.setattr(servicos.cq, "ultima_notificacao", lambda agravo: chamadas.append(1) or date(2024, 5, 25))
    assert servicos.data_referencia("DENG") == servicos.data_referencia("DENG") == date(2024, 5, 25)
    assert len(chamadas) == 1
    cache.limpar()
