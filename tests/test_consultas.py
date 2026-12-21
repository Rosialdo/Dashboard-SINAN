"""Filtros e consultas DuckDB (sinan/consultas.py)."""

import pytest

from sinan import consultas as cq


def test_filtro_monta_sql_com_parametros():
    f = cq.Filtro("DENG", 2020, 2024, por_residencia=False, ufs=("RR", "AM"), municipios=("140010",),
                  contagem="provaveis", sexo=("Feminino",), faixas=("20-29", "30-39"))
    sql, params = f.where()
    assert "uf_not IN (?,?)" in sql and "mun_not IN (?)" in sql
    assert "situacao <> 'Descartado'" in sql
    assert params == [2020, 2024, "RR", "AM", "140010", "Feminino", "20-29", "30-39"]


def test_filtro_confirmados_e_todas():
    assert "confirmado" in cq.Filtro("DENG", 2024, 2024).where()[0]
    sql, params = cq.Filtro("DENG", 2024, 2024, contagem="todas").where()
    assert sql == "ano BETWEEN ? AND ?" and params == [2024, 2024]


def test_filtro_por_semanas_epidemiologicas():
    sql, params = cq.Filtro("DENG", 2024, 2024, contagem="todas", sem_ini=1, sem_fim=20).where()
    # o ano epidemiológico evita contar a semana 1 do ano seguinte, notificada no fim de dezembro
    assert sql == "ano BETWEEN ? AND ? AND sem_epi BETWEEN ? AND ? AND ano_epi = ano"
    assert params == [2024, 2024, 1, 20]
    # sem semanas (e na construção posicional antiga), nada muda
    assert cq.Filtro("DENG", 2024, 2024, True, (), (), "todas").where() == ("ano BETWEEN ? AND ?", [2024, 2024])


@pytest.mark.parametrize("codigo", ["", "D", "DENG'); DROP TABLE mun; --", "../../x", "DENG/..", "ABCDEFGHIJ"])
def test_codigo_de_agravo_invalido(codigo):
    with pytest.raises(cq.AgravoInvalido):
        cq.validar_agravo(codigo)


def test_codigo_valido_vira_maiusculo():
    assert cq.validar_agravo("deng") == "DENG"


def test_agravo_sem_dados(dados_teste):
    assert not cq.tem_dados("DENG")
    with pytest.raises(cq.AgravoInvalido, match="Não há dados"):
        cq.anos("DENG")


def test_consultas_sobre_a_amostra(dados_teste):
    f = cq.Filtro("ACBI", 2006, 2006, contagem="todas")
    assert cq.anos("ACBI") == [2006]
    assert set(cq.ufs_presentes("ACBI")) >= {"PR", "SP"}
    assert cq.total_registros(f) == dados_teste["registros"]
    pagina = cq.registros(f, limite=10, inicio=5)
    assert len(pagina) == 10
    assert cq.indicadores(f)["notificacoes"] == dados_teste["registros"]


def test_contagem_rejeita_coluna_invalida(dados_teste):
    with pytest.raises(ValueError):
        cq.contagem(cq.Filtro("ACBI", 2006, 2006), 'sexo"; DROP TABLE mun; --')


def test_semana_por_municipio_usa_o_local_do_filtro(dados_teste, monkeypatch):
    sqls = []
    monkeypatch.setattr(cq, "_q", lambda sql, params=None: sqls.append(sql) or None)
    cq.semana_por_municipio(cq.Filtro("ACBI", 2006, 2006, por_residencia=True), (1,))
    cq.semana_por_municipio(cq.Filtro("ACBI", 2006, 2006, por_residencia=False), (1,))
    assert "mun_res cod6" in sqls[0] and "mun_not cod6" in sqls[1]


def test_semana_por_municipio_bate_com_por_semana(dados_teste):
    f = cq.Filtro("ACBI", 2006, 2006, contagem="todas")
    m = cq.semana_por_municipio(f, tuple(range(1, 54)))
    # por_semana corta o que tem ano_epi fora de ini..fim; semana_por_municipio não
    m = m[m["ano_epi"].between(2006, 2006)].groupby(["ano_epi", "sem_epi"])["casos"].sum()
    s = cq.por_semana(f).set_index(["ano_epi", "sem_epi"])["casos"]
    assert m.to_dict() == s.to_dict()
    assert cq.totais_por_municipio(f)["casos"].sum() >= s.sum()


def test_ultima_notificacao_e_data_referencia(dados_teste):
    ultima = cq.ultima_notificacao("ACBI")
    assert ultima is not None and ultima.year in (2006, 2007)
    assert cq.indicadores(cq.Filtro("ACBI", 2006, 2006, contagem="todas"))["ultima_notificacao"].date() == ultima
    from sinan.api import servicos
    assert servicos.data_referencia("ACBI") <= ultima
    assert servicos.data_referencia("DENG") is None  # sem dados baixados


def _deng_sintetico(tmp_path, monkeypatch, linhas):
    """Parquet de DENG sem dado real: linhas = (ano, situacao, dias desde a notificação, município)."""
    from datetime import date, timedelta

    import pandas as pd
    from conftest import _redirecionar

    _redirecionar(monkeypatch, tmp_path)
    ref = date(2026, 11, 12)
    (tmp_path / "parquet" / "DENG").mkdir(parents=True)
    df = pd.DataFrame({
        "ano": [a for a, *_ in linhas], "situacao": [s for _, s, *_ in linhas],
        "data_notificacao": [pd.Timestamp(ref - timedelta(days=d)) for _, _, d, _ in linhas],
        "mun_res": [m for *_, m in linhas], "uf_res": "RR", "sexo": "Feminino", "faixa_etaria": "20-29",
        "confirmado": [s == "Confirmado" for _, s, *_ in linhas], "CLASSI_FIN": "1",
    })
    for ano, parte in df.groupby("ano"):  # um arquivo por ano, como o processamento grava
        parte.to_parquet(tmp_path / "parquet" / "DENG" / f"DENG_{ano}.parquet")
    return ref


def test_classificacao_ano_so_notificado_com_outro_ano_classificado(tmp_path, monkeypatch):
    _deng_sintetico(tmp_path, monkeypatch, [(2025, "Confirmado", 400, "140010"), (2026, "Notificado", 90, "140010")])
    assert cq.classificacao_disponivel("DENG", 2026, 2026) is True


def test_em_aberto_conta_lote_sem_classificacao(tmp_path, monkeypatch):
    ref = _deng_sintetico(tmp_path, monkeypatch, [
        (2025, "Confirmado", 400, "140010"),
        (2026, "Notificado", 90, "140010"), (2026, "Notificado", 30, "140010")])
    assert cq.em_aberto_60(cq.Filtro("DENG", 2026, 2026), ref) == 1


def test_ano_sem_coluna_classi_fin_fica_fora(tmp_path, monkeypatch):
    # 2025 com a coluna e classificado; 2026 sem a coluna, tudo "Notificado": não se aplica e não conta
    from datetime import timedelta

    import pandas as pd

    ref = _deng_sintetico(tmp_path, monkeypatch, [(2025, "Confirmado", 400, "140010"),
                                                  (2025, "Notificado", 400, "140010"),
                                                  (2026, "Notificado", 90, "140010")])
    pd.DataFrame({"ano": [2026], "situacao": "Notificado", "confirmado": True,
                  "data_notificacao": pd.Timestamp(ref - timedelta(days=90)), "mun_res": "140010",
                  "uf_res": "RR", "sexo": "Feminino", "faixa_etaria": "20-29",
                  }).to_parquet(tmp_path / "parquet" / "DENG" / "DENG_2026.parquet")
    assert cq.classificacao_disponivel("DENG", 2026, 2026) is False
    assert cq.em_aberto_60(cq.Filtro("DENG", 2026, 2026), ref) == 0
    assert cq.em_aberto_60(cq.Filtro("DENG", 2025, 2026), ref) == 1  # só a de 2025, que tem a coluna
    assert cq.classificacao_disponivel("DENG", 2025, 2026) is True  # a janela tem um ano com a coluna
    assert cq.classificacao_disponivel("DENG", 2026, 2027) is False  # 2027 ainda não baixado não conta


def test_em_aberto_conta_so_sem_classificacao(tmp_path, monkeypatch):
    ref = _deng_sintetico(tmp_path, monkeypatch, [
        (2026, "Em aberto/Ign.", 90, "140010"), (2026, "Em aberto/Ign.", 30, "140010"),
        (2026, "Descartado", 90, "140010"), (2026, "Confirmado", 90, "140010")])
    assert cq.em_aberto_60(cq.Filtro("DENG", 2026, 2026), ref) == 1


def test_em_aberto_zero_e_zero(tmp_path, monkeypatch):
    ref = _deng_sintetico(tmp_path, monkeypatch, [(2026, "Confirmado", 90, "140010")])
    r = cq.em_aberto_60(cq.Filtro("DENG", 2026, 2026), ref)
    assert r == 0 and isinstance(r, int)


def test_em_aberto_recorte_vazio_continua_aplicavel(tmp_path, monkeypatch):
    ref = _deng_sintetico(tmp_path, monkeypatch, [(2026, "Confirmado", 90, "140010")])
    assert cq.classificacao_disponivel("DENG", 2026, 2026) is True
    assert cq.em_aberto_60(cq.Filtro("DENG", 2026, 2026, municipios=("999999",)), ref) == 0


def test_anos_sem_coluna_ignora_nome_fora_do_padrao(tmp_path, monkeypatch):
    import pandas as pd

    _deng_sintetico(tmp_path, monkeypatch, [(2025, "Confirmado", 400, "140010")])
    pd.DataFrame({"ano": [2025]}).to_parquet(tmp_path / "parquet" / "DENG" / "DENG_backup.parquet")
    pd.DataFrame({"ano": [2025]}).to_parquet(tmp_path / "parquet" / "DENG" / "DENG_backup_2025.parquet")
    assert cq.anos_sem_coluna("DENG", "CLASSI_FIN") == []


def test_classificacao_todos_casos(dados_teste):
    assert cq.classificacao_disponivel("ACBI", 2006, 2006) is False


def test_classificacao_toda_notificado(tmp_path, monkeypatch):
    _deng_sintetico(tmp_path, monkeypatch, [(2026, "Notificado", 90, "140010")])
    assert cq.classificacao_disponivel("DENG", 2026, 2026) is False


def test_classificacao_sem_fichas(tmp_path, monkeypatch):
    _deng_sintetico(tmp_path, monkeypatch, [(2026, "Confirmado", 90, "140010")])
    assert cq.classificacao_disponivel("DENG", 2010, 2010) is None


def test_classificacao_todos_casos_sem_fichas(dados_teste):
    assert cq.classificacao_disponivel("ACBI", 2010, 2010) is None


def test_copia_na_pasta_nao_duplica_fichas(tmp_path, monkeypatch):
    import shutil

    _deng_sintetico(tmp_path, monkeypatch, [(2025, "Confirmado", 10, "140010")])
    pasta = tmp_path / "parquet" / "DENG"
    original = next(pasta.glob("*.parquet"))
    for nome in ("DENG_backup_2025", "DENG_2025 (1)", "copia"):
        shutil.copy(original, pasta / f"{nome}.parquet")
    assert cq.conexao().execute(f"SELECT count(*) FROM {cq._fonte('DENG')}").fetchone()[0] == 1
    original.unlink()  # só cópias na pasta: o agravo não tem dados
    assert not cq.tem_dados("DENG") and "DENG" not in cq.agravos_disponiveis()


def test_semanas_valem_em_todas_as_consultas(dados_teste):
    f = cq.Filtro("ACBI", 2006, 2006, contagem="todas")
    fs = cq.Filtro("ACBI", 2006, 2006, contagem="todas", sem_ini=1, sem_fim=10)
    s = cq.por_semana(f)
    esperado = int(s.loc[s["sem_epi"].between(1, 10), "casos"].sum())
    assert 0 < esperado < cq.total_registros(f)
    assert cq.total_registros(fs) == esperado == cq.indicadores(fs)["notificacoes"]
    assert cq.por_semana(fs)["sem_epi"].between(1, 10).all()
    assert cq.por_ano(fs)["casos"].sum() == esperado
    assert cq.contagem(fs, "sexo")["casos"].sum() == esperado
    assert len(cq.registros(fs, limite=None)) == esperado


def test_com_semanas_cada_ano_conta_igual_sozinho_ou_no_periodo(tmp_path, monkeypatch):
    # semana 52 de 2023 notificada em janeiro de 2024: não conta nem em 2024 sozinho nem em 2023-2024
    from test_variacao import _n, _sintetico

    _sintetico(tmp_path, monkeypatch, _n(2023, "2023-12-26", 2) + _n(2024, "2024-12-24", 3)
               + _n(2024, "2024-01-03", 1, ano_epi=2023))
    sem = {"contagem": "todas", "sem_ini": 52, "sem_fim": 52}
    sozinhos = [cq.total_registros(cq.Filtro("DENG", a, a, **sem)) for a in (2023, 2024)]
    assert sozinhos == [2, 3]
    assert cq.total_registros(cq.Filtro("DENG", 2023, 2024, **sem)) == 5
    assert cq.por_ano(cq.Filtro("DENG", 2023, 2024, **sem))["casos"].tolist() == [2, 3]
