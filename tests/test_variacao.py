"""Variação em relação ao mesmo período do ano anterior (N11)."""

import shutil
from datetime import date

import pandas as pd
import pytest

from sinan import consultas as cq
from sinan.api import cache, servicos


def _sintetico(tmp_path, monkeypatch, linhas):
    """Parquet de DENG sem dado real: linhas = (ano do arquivo, data de notificação, confirmado, óbito, ano_epi).
    Toda ficha é da semana epidemiológica 52 (só pesa com o filtro de semanas)."""
    from conftest import _redirecionar

    _redirecionar(monkeypatch, tmp_path)
    cache.limpar()
    pasta = tmp_path / "parquet" / "DENG"
    shutil.rmtree(pasta, ignore_errors=True)  # o mesmo teste pode montar dois cenários
    pasta.mkdir(parents=True)
    df = pd.DataFrame({
        "ano": [a for a, *_ in linhas], "data_notificacao": [pd.Timestamp(d) for _, d, *_ in linhas],
        "confirmado": [c for _, _, c, *_ in linhas], "obito": [o for *_, o, _ in linhas],
        "ano_epi": [e for *_, e in linhas], "sem_epi": 52, "situacao": "Confirmado", "uf_res": "RR", "mun_res": "140010",
        "sexo": "Feminino", "faixa_etaria": "20-29",
    })
    for ano, parte in df.groupby("ano"):  # um arquivo por ano, como o processamento grava
        parte.to_parquet(tmp_path / "parquet" / "DENG" / f"DENG_{ano}.parquet")


@pytest.fixture
def cenario(tmp_path, monkeypatch):
    """Grava as linhas e fixa a data de referência e os anos baixados."""
    def montar(linhas, data, cobertos, f=None):
        _sintetico(tmp_path, monkeypatch, linhas)
        monkeypatch.setattr(servicos, "data_referencia", lambda agravo: data)
        monkeypatch.setattr(servicos.cq, "anos_notificacao_cobertos", lambda agravo, ufs: cobertos)
        return servicos.variacao_ano_anterior(f or cq.Filtro("DENG", 2019, 2024), ("RR",))
    yield montar
    cache.limpar()


def _n(ano, data, n, confirmado=True, obito=False, ano_epi=None):
    return [(ano, data, confirmado, obito, ano_epi or ano)] * n


def test_fim_da_semana_epidemiologica():
    assert servicos.fim_semana_epi(2024, 20) == date(2024, 5, 18)
    assert servicos.fim_semana_epi(2023, 20) == date(2023, 5, 20)
    assert servicos.fim_semana_epi(2025, 1) == date(2025, 1, 4)  # a semana 1 de 2025 começa em 29/12/2024


def test_totais_por_ano_corta_pela_data_e_separa_anos(tmp_path, monkeypatch):
    _sintetico(tmp_path, monkeypatch, _n(2023, "2023-02-01", 1) + _n(2023, "2023-08-01", 1)
               + _n(2024, "2024-02-01", 1, obito=True) + _n(2024, "2024-02-02", 1, confirmado=False))
    df = cq.totais_por_ano(cq.Filtro("DENG", 2023, 2024, contagem="confirmados"),
                           [(2023, date(2023, 5, 20)), (2024, date(2024, 5, 18))])
    assert df.to_dict("records") == [
        {"ano": 2023, "notificacoes": 1, "confirmados": 1, "obitos": 0},
        {"ano": 2024, "notificacoes": 2, "confirmados": 1, "obitos": 1}]


def test_totais_por_ano_sem_corte_conta_o_ano_inteiro(tmp_path, monkeypatch):
    _sintetico(tmp_path, monkeypatch, _n(2023, "2023-12-30", 2) + _n(2023, None, 1))
    df = cq.totais_por_ano(cq.Filtro("DENG", 2023, 2023), [(2023, None)])
    assert df["notificacoes"].tolist() == [3]  # sem data de notificação também conta, como no quadro


def test_usa_o_ano_de_notificacao_como_os_quadros(cenario):
    # notificada em janeiro de 2024 com sintomas em dezembro (ano epidemiológico 2023): é de 2024,
    # como no quadro de notificações e no gráfico por ano
    v = cenario(_n(2023, "2023-03-01", 4) + _n(2024, "2024-03-01", 4) + _n(2024, "2024-01-02", 2, ano_epi=2023),
                date(2024, 5, 25), [2023, 2024])
    assert v["notificacoes"] == 50.0


def test_corta_o_ano_anterior_na_semana_de_referencia(cenario):
    v = cenario(_n(2023, "2023-03-10", 4) + _n(2023, "2023-10-01", 50) + _n(2024, "2024-03-08", 6),
                date(2024, 5, 25), [2023, 2024])
    assert v["ano"] == 2024 and v["ano_anterior"] == 2023 and v["semana"] == 20
    assert v["intervalo"] is False and v["semana_corte"] == 20
    assert v["notificacoes"] == 50.0  # 6 contra 4, não 6 contra 54
    assert v["confirmados"] == 50.0


def test_ultimo_dia_da_semana_entra_e_o_seguinte_nao(cenario):
    # semana 20: até 18/05/2024 e, em 2023, até 20/05/2023
    v = cenario(_n(2023, "2023-05-20", 2) + _n(2023, "2023-05-21", 9) + _n(2024, "2024-05-18", 3)
                + _n(2024, "2024-05-19", 9), date(2024, 5, 25), [2023, 2024])
    assert v["notificacoes"] == 50.0


def test_ano_fechado_compara_o_ano_inteiro_sem_o_arquivo_seguinte(cenario):
    # todas as notificações de 2024 estão no arquivo de 2024: o de 2025 não é preciso
    v = cenario(_n(2023, "2023-10-01", 4) + _n(2024, "2024-12-28", 2), date(2025, 3, 1), [2023, 2024])
    assert v["semana"] == 53 and v["notificacoes"] == -50.0


def test_arquivos_vizinhos_nao_mudam_a_variacao(cenario):
    # ficha de ano epidemiológico 2024 guardada no arquivo de 2026, e ficha de 2023 no de 2022:
    # são notificações de 2026 e de 2022, fora da comparação (e fora dos quadros de 2023 e 2024)
    base = _n(2023, "2023-10-01", 4) + _n(2024, "2024-10-01", 6)
    vizinhos = _n(2026, "2026-01-05", 5, ano_epi=2024) + _n(2022, "2022-12-30", 5, ano_epi=2023)
    sem = cenario(base, date(2025, 3, 1), [2023, 2024])
    com = cenario(base + vizinhos, date(2025, 3, 1), [2022, 2023, 2024, 2026], f=cq.Filtro("DENG", 2019, 2024))
    assert sem == com and sem["notificacoes"] == 50.0


def test_sem_ano_anterior_baixado_nao_ha_variacao(cenario):
    assert cenario(_n(2024, "2024-03-01", 6), date(2024, 5, 25), [2024]) is None


def test_semana_de_referencia_antes_do_ano_nao_ha_variacao(cenario):
    assert cenario(_n(2023, "2023-03-01", 4), date(2024, 1, 3), [2023, 2024]) is None


def test_sem_data_de_referencia_nao_ha_variacao(cenario):
    assert cenario(_n(2023, "2023-03-01", 4), None, [2023, 2024]) is None


def test_anterior_zero_vira_none(cenario):
    v = cenario(_n(2023, "2023-03-01", 4) + _n(2024, "2024-03-01", 2, obito=True), date(2024, 5, 25), [2023, 2024])
    assert v["obitos"] is None and v["notificacoes"] == -50.0


def test_ano_sem_fichas_conta_zero(cenario):
    v = cenario(_n(2023, "2023-03-01", 4) + _n(2024, "2024-08-01", 1), date(2024, 5, 25), [2023, 2024])
    assert v["notificacoes"] == -100.0


def test_sem_sensiveis_tira_a_variacao():
    ind = {"obitos": 1, "letalidade": 1.0, "hospitalizados": 0, "hosp_informado": 0,
           "variacao": {"ano": 2024, "ano_anterior": 2023, "semana": 20,
                        "notificacoes": 10.0, "confirmados": 5.0, "obitos": 50.0}}
    assert servicos.sem_sensiveis(ind)["variacao"] is None
    assert ind["variacao"]["obitos"] == 50.0  # não altera o dicionário original


def test_data_referencia_fica_no_cache(tmp_path, monkeypatch):
    _sintetico(tmp_path, monkeypatch, _n(2024, "2024-03-01", 1))
    chamadas = []
    monkeypatch.setattr(servicos, "data_dos_arquivos", lambda agravo: None)
    monkeypatch.setattr(servicos.cq, "ultima_notificacao", lambda agravo: chamadas.append(1) or date(2024, 5, 25))
    assert servicos.data_referencia("DENG") == servicos.data_referencia("DENG") == date(2024, 5, 25)
    assert len(chamadas) == 1
    cache.limpar()


def test_com_semanas_informa_o_intervalo_comparado(cenario, monkeypatch):
    import pandas as pd
    df = pd.DataFrame({"ano": [2023, 2024], "notificacoes": [4, 6], "confirmados": [4, 6], "obitos": [0, 0]})
    monkeypatch.setattr(servicos.cq, "totais_por_ano", lambda f, cortes: df)
    f = cq.Filtro("DENG", 2023, 2024, sem_ini=10, sem_fim=15)
    v = cenario(_n(2023, "2023-03-01", 1), date(2024, 5, 25), [2023, 2024], f=f)  # referência: semana 20
    assert (v["semana_ini"], v["semana"], v["notificacoes"]) == (10, 15, 50.0)
    assert (v["intervalo"], v["semana_corte"]) == (True, 20)  # notificadas até a semana de referência
    # semana de referência antes do intervalo: ainda não há semana do intervalo para comparar
    sem = cq.Filtro("DENG", 2023, 2024, sem_ini=25, sem_fim=30)
    assert cenario(_n(2023, "2023-03-01", 1), date(2024, 5, 25), [2023, 2024], f=sem) is None


def test_com_semanas_cada_ano_so_conta_as_suas_semanas(cenario):
    # semana 52 de 2023 notificada em 2024: com o filtro de semanas, não é da semana 52 de 2024 (fica fora
    # do indicador de 2024 sozinho), então também não entra na comparação
    f = cq.Filtro("DENG", 2024, 2024, sem_ini=52, sem_fim=52)
    v = cenario(_n(2023, "2023-12-26", 1) + _n(2024, "2024-12-24", 1) + _n(2024, "2024-01-03", 1, ano_epi=2023),
                date(2025, 3, 1), [2023, 2024], f=f)
    assert (v["semana_ini"], v["semana"], v["notificacoes"]) == (52, 52, 0.0)
    assert (v["intervalo"], v["semana_corte"]) == (True, 53)  # ano encerrado: o ano inteiro de notificação
