"""Tela "Exige atenção esta semana": ``servicos.atencao`` e a rota ``/api/atencao``."""

from datetime import date

import pandas as pd
import pytest

from sinan import consultas as cq
from sinan import processar
from sinan.api import servicos
from tests.test_api import cache_limpo  # noqa: F401

pytestmark = pytest.mark.usefixtures("cache_limpo")  # o cache não pode levar um teste para o outro

S44 = date(2026, 11, 12)  # semana 44 de 2026 (01/11 a 07/11)


def _canal(q1, q3):
    return {"ano": 0, "semanas": [{"sem_epi": w, "q1": q1, "mediana": q1, "q3": q3} for w in range(1, 54)]}


def simular(mp, agravos: dict, reg: dict | None = None) -> dict:
    """Agravos sem dado real. Cada um: data, cobertos, disp, canal ((q1, q3), motivo ou exceção),
    casos, muns [(cod6, casos, esperado, alerta)] e em_aberto. ``reg`` guarda os filtros recebidos."""
    cfg = {a: {"data": S44, "cobertos": list(range(2015, 2027)), "disp": True, "canal": (1.0, 5.0),
               "casos": 3, "muns": [], "em_aberto": 2, **c} for a, c in agravos.items()}
    reg = {} if reg is None else reg
    mp.setattr(cq, "agravos_disponiveis", lambda: sorted(cfg))
    mp.setattr(servicos, "data_referencia", lambda a: cfg[a]["data"])
    mp.setattr(cq, "anos_notificacao_cobertos", lambda a, ufs: cfg[a]["cobertos"])
    mp.setattr(cq, "classificacao_disponivel", lambda a, i, f: cfg[a]["disp"])
    mp.setattr(servicos, "nomes_municipios", lambda: {})

    def canal(f, area):
        reg.setdefault("canal", []).append(f)
        c = cfg[f.agravo]["canal"]
        if isinstance(c, Exception):
            raise c
        return (None, c) if isinstance(c, str) else (_canal(*c), None)

    def por_semana(f):
        reg.setdefault("por_semana", []).append(f)
        s, n = servicos.semana_referencia(cfg[f.agravo]["data"]), cfg[f.agravo]["casos"]
        return pd.DataFrame({"ano_epi": [s["ano"]], "sem_epi": [s["semana"]], "casos": [n]}).iloc[:1 if n else 0]

    def alerta(f, area):
        r = pd.DataFrame([(c, n, 1.0, e, al, None, e == 0) for c, n, e, al in cfg[f.agravo]["muns"]],
                         columns=["cod6", "casos_semana", "q1", "esperado_ate", "alerta", "alerta_motivo", "faixa_zero"])
        return None, r

    def em_aberto(f, ref):
        reg.setdefault("em_aberto", []).append(f)
        return cfg[f.agravo]["em_aberto"]

    mp.setattr(servicos, "canal_endemico", canal)
    mp.setattr(cq, "por_semana", por_semana)
    mp.setattr(servicos, "alerta_municipios", alerta)
    mp.setattr(cq, "em_aberto_60", em_aberto)
    return cfg


def _pedir(cliente, **params):
    r = cliente.get("/api/atencao", params={"agravo": "ACBI", **params})
    assert r.status_code == 200, r.text
    return r.json()


def _item(d, agravo):
    return next(i for i in d["itens"] if i["agravo"] == agravo)


def test_atencao_sem_historico(cliente, dados_teste):
    d = cliente.get("/api/atencao", params={"agravo": "ACBI"}).json()
    i = next(i for i in d["itens"] if i["agravo"] == "ACBI")
    assert i["estado"] == "sem_historico" and i["casos"] is None and i["em_aberto_60"] is None
    assert i["motivo_historico"] == "sem_cobertura" and d["contagem"] == "nao_descartadas"


def test_atencao_sem_dados_do_periodo(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"cobertos": list(range(2015, 2026))}})
    i = _item(_pedir(cliente), "DENG")
    assert i["estado"] == "sem_dados_periodo" and i["casos"] is None


def test_atencao_inventario_coberto_e_arquivo_vazio(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"disp": None}})
    i = _item(_pedir(cliente), "DENG")
    assert i["estado"] == "sem_dados_periodo" and i["casos"] is None and i["em_aberto_60"] is None


def test_atencao_semana_53_sem_o_arquivo_seguinte(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"data": date(2021, 1, 6), "cobertos": list(range(2010, 2021))}})
    assert _item(_pedir(cliente), "DENG")["estado"] == "sem_dados_periodo"


def test_atencao_semana_1_pega_dezembro(cliente, monkeypatch):
    reg = {}
    simular(monkeypatch, {"DENG": {"data": date(2025, 1, 11), "cobertos": list(range(2015, 2026))}}, reg)
    i = _item(_pedir(cliente), "DENG")
    assert i["semana"]["ano"] == 2025 and i["semana"]["semana"] == 1 and i["casos"] == 3
    (f,) = reg["por_semana"]
    assert f.ano_ini == 2024 and f.ano_fim == 2026 and f.contagem == "provaveis"


def test_atencao_usa_o_ano_da_semana_no_canal(cliente, monkeypatch):
    reg = {}
    simular(monkeypatch, {"DENG": {"data": date(2026, 1, 10)}}, reg)  # semana 53 de 2025
    _pedir(cliente, ini=2006, fim=2006, contagem="confirmados")
    (f,) = reg["canal"]
    assert f.ano_fim == 2025 and f.contagem == "provaveis"


def test_atencao_janela_das_pendencias(cliente, monkeypatch):
    reg = {}
    simular(monkeypatch, {"DENG": {}, "HANS": {"data": date(2021, 1, 6), "cobertos": list(range(2010, 2022))}}, reg)
    _pedir(cliente)
    anos = {f.agravo: (f.ano_ini, f.ano_fim) for f in reg["em_aberto"]}
    assert anos == {"DENG": (2025, 2026), "HANS": (2019, 2021)}


def test_atencao_pendencias_nao_se_aplicam(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"disp": False}})
    i = _item(_pedir(cliente), "DENG")
    assert i["em_aberto_60"] is None and i["estado"] in ("acima", "dentro", "abaixo") and i["casos"] == 3


def test_atencao_semana_sem_casos_e_nivel_e_nao_falta(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"casos": 0}})
    i = _item(_pedir(cliente), "DENG")
    assert i["estado"] == "abaixo" and i["casos"] == 0 and i["esperado_ate"] == 5.0 and i["em_aberto_60"] == 2


def test_atencao_erro_num_agravo_nao_derruba_os_outros(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {}, "HANS": {"canal": RuntimeError("falhou")}})
    d = _pedir(cliente)
    assert _item(d, "HANS")["estado"] == "erro" and _item(d, "HANS")["casos"] is None
    assert _item(d, "DENG")["estado"] == "dentro" and _item(d, "DENG")["casos"] == 3


def test_atencao_erro_nao_fica_no_cache(cliente, monkeypatch):
    cfg = simular(monkeypatch, {"DENG": {}, "HANS": {"canal": RuntimeError("falhou")}})
    assert _item(_pedir(cliente), "HANS")["estado"] == "erro"
    cfg["HANS"]["canal"] = (1.0, 5.0)
    assert _item(_pedir(cliente), "HANS")["estado"] == "dentro"


def test_atencao_cache_separa_os_recortes(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {}})
    original, chamadas = servicos.atencao_item, []
    monkeypatch.setattr(servicos, "atencao_item", lambda a, ctx: chamadas.append(a) or original(a, ctx))
    _pedir(cliente)
    assert len(chamadas) == 1
    _pedir(cliente)
    _pedir(cliente, ini=2006, fim=2006)
    assert len(chamadas) == 1
    for extra in ({"mun": "410690"}, {"ufs": "PR"}, {"sexo": "Feminino"}, {"faixa": "20-29"}, {"local": "not"}):
        antes = len(chamadas)
        _pedir(cliente, **extra)
        assert len(chamadas) == antes + 1, extra


def test_atencao_nao_depende_da_contagem_do_filtro(dados_teste, monkeypatch):
    # direto no serviço: pela rota, o ACBI força a contagem "todas" e os dois pedidos chegariam iguais
    from sinan.api.filtros import Contexto
    simular(monkeypatch, {"DENG": {}, "HANS": {"casos": 9}})
    original, chamadas = servicos.atencao_item, []
    monkeypatch.setattr(servicos, "atencao_item", lambda a, ctx: chamadas.append(a) or original(a, ctx))
    confirmados = Contexto(cq.Filtro("DENG", 2026, 2026, contagem="confirmados"), ("RR",))
    todas = Contexto(cq.Filtro("DENG", 2026, 2026, contagem="todas"), ("RR",))
    a = servicos.atencao(confirmados)
    assert a == servicos.atencao(todas) and sorted(chamadas) == ["DENG", "HANS"]  # uma vez por agravo
    from sinan.api import cache
    cache.limpar()
    assert a == servicos.atencao(todas)


def test_atencao_arquivo_vazio_de_agravo_todos_casos(cliente, monkeypatch):
    simular(monkeypatch, {"HANS": {"disp": None, "casos": 0}})
    i = _item(_pedir(cliente), "HANS")
    assert i["estado"] == "sem_dados_periodo" and i["casos"] is None


def test_atencao_ordena(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"casos": 9}, "HANS": {}, "ACBI": {"canal": "sem_cobertura"},
                          "TUBE": {"canal": RuntimeError("falhou")}})
    d = _pedir(cliente)
    assert [i["agravo"] for i in d["itens"]] == ["DENG", "HANS", "ACBI", "TUBE"]
    assert [i["estado"] for i in d["itens"]] == ["acima", "dentro", "sem_historico", "erro"]


def test_atencao_ordena_acima_pelo_excesso_e_municipios(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"casos": 7}, "HANS": {"casos": 20, "muns": [
        ("140010", 2, 1.0, "acima"), ("140005", 5, 1.0, "acima"), ("140002", 2, 1.0, "acima"),
        ("140003", 9, 1.0, "dentro")]}})
    d = _pedir(cliente)
    assert [i["agravo"] for i in d["itens"]] == ["HANS", "DENG"]
    muns = _item(d, "HANS")["municipios_acima"]
    assert [m["cod6"] for m in muns] == ["140005", "140002", "140010"]
    assert muns[0] == {"cod6": "140005", "municipio": "140005", "casos_semana": 5, "esperado_ate": 1.0,
                       "faixa_zero": False}


def test_atencao_semana_por_agravo(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {}, "HANS": {"data": date(2026, 10, 15)}})
    d = _pedir(cliente)
    assert _item(d, "DENG")["semana"]["semana"] == 44 and _item(d, "HANS")["semana"]["semana"] == 40
    assert d["semana"]["semana"] == 44 and d["semana"]["inicio"] == "2026-11-01"


def test_atencao_semana_do_topo_vem_dos_itens_com_nivel(cliente, monkeypatch):
    # ZIKA tem a semana mais nova (45), mas sem os dados do período; os níveis mostrados são da 44
    cfg = simular(monkeypatch, {"DENG": {}, "ZIKA": {"data": date(2026, 11, 19), "disp": None}})
    d = _pedir(cliente)
    assert _item(d, "ZIKA")["estado"] == "sem_dados_periodo" and _item(d, "ZIKA")["semana"]["semana"] == 45
    assert d["semana"]["semana"] == 44
    from sinan.api import cache
    cache.limpar()
    cfg["DENG"]["canal"] = "sem_cobertura"  # nenhum item com nível: fica a mais recente que houver
    assert _pedir(cliente)["semana"]["semana"] == 45


def test_atencao_contagem_exclui_so_descartados(cliente, monkeypatch, tmp_path):
    from conftest import _redirecionar
    _redirecionar(monkeypatch, tmp_path)
    linhas = {"DENG": ["Confirmado", "Descartado", "Em aberto/Ign.", "Inconclusivo", "Outra classificação"],
              "HANS": ["Notificado"] * 3}
    for agravo, situacoes in linhas.items():
        (tmp_path / "parquet" / agravo).mkdir(parents=True)
        pd.DataFrame({"ano": 2026, "ano_epi": 2026, "sem_epi": 44, "situacao": situacoes,
                      "confirmado": [s == "Confirmado" for s in situacoes],
                      "data_notificacao": pd.Timestamp(2026, 11, 3), "uf_res": "RR", "mun_res": "140010",
                      "uf_not": "RR", "mun_not": "140010", "sexo": "Feminino", "faixa_etaria": "20-29",
                      "CLASSI_FIN": "1",  # como no arquivo real: ano sem a coluna fica fora da conta
                      }).to_parquet(tmp_path / "parquet" / agravo / f"{agravo}_2026.parquet")
    monkeypatch.setattr(servicos, "data_referencia", lambda a: S44)
    monkeypatch.setattr(cq, "anos_notificacao_cobertos", lambda a, ufs: list(range(2015, 2027)))
    monkeypatch.setattr(servicos, "canal_endemico", lambda f, area: (_canal(1.0, 2.0), None))
    monkeypatch.setattr(servicos, "alerta_municipios", lambda f, area: (None, pd.DataFrame(
        columns=["cod6", "casos_semana", "q1", "esperado_ate", "alerta", "alerta_motivo", "faixa_zero"])))
    d = _pedir(cliente, agravo="DENG", ufs="RR")
    assert _item(d, "DENG")["casos"] == 4 and _item(d, "HANS")["casos"] == 3
    assert _item(d, "DENG")["em_aberto_60"] == 0 and _item(d, "HANS")["em_aberto_60"] is None


def test_atencao_local_mostra_srag(cliente_local_com_srag):
    d = _pedir(cliente_local_com_srag, agravo="SRAG")
    assert "SRAG" in [i["agravo"] for i in d["itens"]] and d["contagens_ocultas"] is False


def test_atencao_pendencias_sem_historico(cliente, monkeypatch):
    simular(monkeypatch, {"DENG": {"canal": "sem_cobertura", "em_aberto": 7}})
    i = _item(_pedir(cliente), "DENG")
    assert i["estado"] == "sem_historico" and i["casos"] is None and i["em_aberto_60"] == 7


def test_atencao_pendencias_sem_historico_nao_se_aplica(cliente, monkeypatch):
    simular(monkeypatch, {"HANS": {"canal": "sem_cobertura", "disp": False}})
    assert _item(_pedir(cliente), "HANS")["em_aberto_60"] is None


def test_atencao_pendencias_no_recorte_da_area(cliente, monkeypatch):
    reg = {}
    simular(monkeypatch, {"DENG": {}}, reg)
    _pedir(cliente)
    assert reg["em_aberto"][-1].ufs == reg["por_semana"][-1].ufs and reg["em_aberto"][-1].ufs


def test_atencao_pendencias_com_uf_escolhida(cliente, monkeypatch):
    reg = {}
    simular(monkeypatch, {"DENG": {}}, reg)
    _pedir(cliente, ufs="RR")
    assert reg["em_aberto"][-1].ufs == ("RR",)


def test_atencao_ignora_as_semanas_do_filtro(cliente, monkeypatch):
    # a tela é sobre a semana de referência: um intervalo que não a contém não pode zerar nem quebrar o item
    reg = {}
    simular(monkeypatch, {"DENG": {}}, reg)
    i = _item(_pedir(cliente, semini=1, semfim=2), "DENG")
    assert i["estado"] == "dentro" and i["casos"] == 3
    assert all(f.sem_ini is None and f.sem_fim is None for k in ("canal", "por_semana", "em_aberto") for f in reg[k])


# ------------------------------------------------------------- data do arquivo usado
def _inventario(mp, **datas):
    """Inventário só com as datas: ``DENG_2026="05-12-26 03:32PM"``."""
    inv = {k: {"agravo": k[:4], "ano": int(k[5:]), "data_ftp": d} for k, d in datas.items()}
    mp.setattr(processar, "ler_inventario", lambda: inv)


def test_atencao_data_e_a_do_arquivo_usado(cliente, monkeypatch):
    simular(monkeypatch, {
        "DENG": {},
        "HANS": {"data": date(2025, 12, 20)},  # já há arquivo de 2026, mas a semana avaliada é de 2025
        "ZIKA": {"data": date(2026, 1, 10)}})  # semana 53 de 2025, avaliada com o arquivo de 2026
    _inventario(monkeypatch, DENG_2025="03-17-26 01:00PM", DENG_2026="05-12-26 03:32PM",
                HANS_2025="02-27-26 01:00PM", HANS_2026="05-13-26 01:00PM",
                ZIKA_2025="02-28-26 01:00PM", ZIKA_2026="23-11-2026")
    d = _pedir(cliente)
    assert _item(d, "DENG")["arquivo"] == {"ano": 2026, "data": "2026-05-12"}
    assert _item(d, "HANS")["arquivo"] == {"ano": 2025, "data": "2026-02-27"}
    assert _item(d, "ZIKA")["semana"]["ano"] == 2025
    assert _item(d, "ZIKA")["arquivo"] == {"ano": 2026, "data": "2026-11-23"}


@pytest.mark.parametrize("data_ftp", ["", None, "ilegível"])
def test_atencao_arquivo_sem_data(cliente, monkeypatch, data_ftp):
    simular(monkeypatch, {"DENG": {}})
    _inventario(monkeypatch, DENG_2025="03-17-26 01:00PM", DENG_2026=data_ftp)
    assert _item(_pedir(cliente), "DENG")["arquivo"] == {"ano": 2026, "data": None}  # nunca a data de outro ano


@pytest.mark.parametrize(("caso", "estado", "usado"), [
    ({"canal": "sem_cobertura"}, "sem_historico", True),
    ({"disp": None}, "sem_dados_periodo", True),  # arquivo baixado e vazio: foi lido
    ({"cobertos": list(range(2015, 2026))}, "sem_dados_periodo", False),
    ({"data": None}, "sem_dados_periodo", False),
    ({"canal": RuntimeError("falhou")}, "erro", False)])
def test_atencao_data_so_do_arquivo_que_foi_usado(cliente, monkeypatch, caso, estado, usado):
    simular(monkeypatch, {"DENG": caso})
    _inventario(monkeypatch, DENG_2026="05-12-26 03:32PM")
    i = _item(_pedir(cliente), "DENG")
    assert i["estado"] == estado
    assert i["arquivo"] == ({"ano": 2026, "data": "2026-05-12"} if usado else None)
