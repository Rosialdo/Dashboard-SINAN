"""Modo publicado (SINAN_MODO=publico): domínio configurável e só leitura."""

from pathlib import Path

import pytest
from starlette.testclient import TestClient

from sinan import config
from sinan.api import criar_app
from tests.test_api import _alerta_falso, cache_limpo  # noqa: F401

DOMINIO = "painel.exemplo.br"


@pytest.fixture
def cliente_publico(dados_teste, monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", DOMINIO)
    with TestClient(criar_app(), base_url=f"https://{DOMINIO}") as c:
        yield c


def test_publico_aceita_dominio_configurado(cliente_publico):
    r = cliente_publico.get("/api/meta", headers={"Origin": f"https://{DOMINIO}"})
    assert r.status_code == 200, r.text


def test_publico_recusa_outro_dominio(cliente_publico):
    assert cliente_publico.get("/api/meta", headers={"Host": "outro.br"}).status_code == 403


def test_publico_aceita_host_local_do_proxy(cliente_publico):
    r = cliente_publico.get("/api/meta", headers={"Host": "127.0.0.1:8501", "Origin": f"https://{DOMINIO}"})
    assert r.status_code == 200, r.text


@pytest.mark.parametrize("host, origem", [
    (DOMINIO, f"http://{DOMINIO}"),                  # o próprio domínio, mas sem HTTPS
    ("127.0.0.1:8501", "http://127.0.0.1:8501"),     # endereço interno do painel, atrás do proxy
    ("localhost", "http://localhost"),
    (DOMINIO, f"https://{DOMINIO}.atacante.br"),     # parecido com o domínio, mas é outro
    (DOMINIO, "null"),                               # página aberta de arquivo ou de um iframe isolado
])
def test_publico_so_aceita_origem_https_do_dominio(cliente_publico, host, origem):
    # o site publicado só existe em https://: qualquer outra origem é outra página tentando usar a API
    r = cliente_publico.get("/api/meta", headers={"Host": host, "Origin": origem})
    assert r.status_code == 403, origem
    assert r.json()["erro"] == "Origem não permitida."


def test_publico_aceita_pedido_sem_origem(cliente_publico):
    # o navegador não manda Origin em GET da própria página; o healthcheck do Docker também não
    assert cliente_publico.get("/api/meta").status_code == 200
    assert cliente_publico.get("/api/meta", headers={"Host": "127.0.0.1:8501"}).status_code == 200


def test_local_continua_aceitando_a_propria_pagina(dados_teste, monkeypatch):
    monkeypatch.delenv("SINAN_MODO", raising=False)
    with TestClient(criar_app(), base_url="http://localhost:8501") as c:
        assert c.get("/api/meta", headers={"Origin": "http://localhost:8501"}).status_code == 200
        assert c.get("/api/meta", headers={"Origin": "https://localhost:8501"}).status_code == 403


def test_publico_recusa_post(cliente_publico):
    assert cliente_publico.post("/api/meta", json={}).status_code == 403


def test_publico_sem_hosts_nao_sobe(monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", "")
    with pytest.raises(RuntimeError, match="SINAN_HOSTS"):
        criar_app()


def test_hosts_normalizados(monkeypatch):
    monkeypatch.setenv("SINAN_HOSTS", " Painel.Exemplo.BR , ,b.br")
    assert config.hosts_publicos() == {"painel.exemplo.br", "b.br"}
    monkeypatch.setenv("SINAN_HOSTS", "a.br:443")
    with pytest.raises(ValueError):
        config.hosts_publicos()


def test_local_continua_recusando_dominio_de_fora(dados_teste, monkeypatch):
    monkeypatch.delenv("SINAN_MODO", raising=False)
    with TestClient(criar_app(), base_url=f"https://{DOMINIO}") as c:
        assert c.get("/api/meta").status_code == 403


def test_pasta_de_dados_pelo_ambiente():
    assert config._pasta_dados({"SINAN_DADOS": "/srv/x"}) == Path("/srv/x")
    assert config._pasta_dados({}) == config.RAIZ / "dados"


# ---------------------------------------------------------------- só leitura, sem fichas
@pytest.mark.parametrize("url", ["/api/docs", "/api/openapi.json", "/api/dados", "/api/dados/status",
                                 "/api/tabulacao", "/api/tabulacao/exportar"])
def test_publico_rota_desligada_igual_a_endereco_inexistente(cliente_publico, url):
    r, inexistente = cliente_publico.get(url), cliente_publico.get("/api/nao-existe")
    assert r.status_code == inexistente.status_code == 404
    assert r.json() == inexistente.json() == {"erro": "Endereço não encontrado."}
    assert r.headers == inexistente.headers


@pytest.mark.parametrize("url", ["/api/registros?agravo=ACBI", "/api/exportar?agravo=ACBI&formato=xlsx",
                                 "/api/exportar?agravo=ACBI&formato=csv", "/api/exportar?agravo=ACBI&formato=csv_completo"])
def test_publico_sem_fichas(cliente_publico, url):
    r = cliente_publico.get(url)
    assert r.status_code == 403
    assert r.json()["erro"] == "Não disponível na versão publicada do painel."


def test_publico_exporta_resumo_por_municipio(cliente_publico):
    r = cliente_publico.get("/api/exportar?agravo=ACBI&formato=municipios")
    assert r.status_code == 200
    assert "attachment" in r.headers["content-disposition"]


def test_publico_soma_por_regional_sem_obitos(cliente_publico):
    # como na tabela por município: os óbitos de uma regional pequena também são detalhe local
    regs = cliente_publico.get("/api/mapa?agravo=ACBI").json()["regionais"]
    assert len(regs) > 1 and all("obitos" not in r for r in regs)
    r = cliente_publico.get("/api/exportar?agravo=ACBI&formato=regionais")
    assert r.status_code == 200 and "Óbitos" not in r.content.decode("utf-8-sig").splitlines()[0]


def test_publico_mapa_e_exportacao_com_suavizada(cliente_publico, municipio):
    muns = cliente_publico.get("/api/mapa?agravo=ACBI").json()["municipios"]
    assert any(m["incidencia_suavizada"] is not None for m in muns)
    assert all("obitos" not in m for m in muns)
    cab = cliente_publico.get("/api/exportar?agravo=ACBI&formato=municipios").content.decode("utf-8-sig").splitlines()[0]
    assert "Incidência suavizada por 100 mil hab./ano" in cab and "Óbitos" not in cab
    um = cliente_publico.get(f"/api/mapa?agravo=ACBI&mun={municipio}").json()["municipios"]
    assert [m["incidencia_suavizada"] for m in um] == [None]


@pytest.mark.parametrize("rota", ["visao", "mapa", "perfil", "variavel", "qualidade"])
def test_publico_consultas_agregadas_funcionam(cliente_publico, rota):
    assert cliente_publico.get(f"/api/{rota}?agravo=ACBI").status_code == 200


def test_publico_erro_interno_sem_detalhes(dados_teste, monkeypatch):
    import re

    from sinan.api import cache, servicos

    def falha(*a, **k):
        raise RuntimeError("segredo")

    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", DOMINIO)
    monkeypatch.setattr(servicos, "indicadores", falha)
    cache.limpar()
    with TestClient(criar_app(), base_url=f"https://{DOMINIO}", raise_server_exceptions=False) as c:
        r = c.get("/api/visao?agravo=ACBI")
    cache.limpar()
    assert r.status_code == 500
    assert "segredo" not in r.text
    assert re.search(r"código [0-9a-f]{8}\b", r.json()["erro"])


def test_meta_informa_modo_publico(cliente_publico):
    d = cliente_publico.get("/api/meta").json()
    assert d["publico"] is True and d["telas_ocultas"] == ["dados", "atualizar", "tabulacao"]
    assert d["agravos"][0]["datas"] == {"2006": "2007-01-01"}  # a data do arquivo de cada ano vale também no site


def test_meta_informa_modo_local(cliente):
    d = cliente.get("/api/meta").json()
    assert d["publico"] is False and d["telas_ocultas"] == []


# ---------------------------------------------------------------- variáveis sensíveis por município
@pytest.fixture
def municipio(cliente_publico):
    """Um município da amostra com casos."""
    return cliente_publico.get("/api/mapa?agravo=ACBI&contagem=todas").json()["municipios"][0]["cod6"]


def test_amostra_tem_variaveis_sensiveis(cliente_publico):
    from sinan.api import servicos
    campos = {v["campo"] for v in cliente_publico.get("/api/variaveis?agravo=ACBI").json()}
    assert campos & servicos.CAMPOS_SENSIVEIS, campos  # sem isso os testes abaixo não provariam nada


def test_publico_municipio_sem_obitos_nem_hospitalizacao(cliente_publico, municipio):
    d = cliente_publico.get(f"/api/visao?agravo=ACBI&contagem=todas&mun={municipio}").json()
    ind = d["indicadores"]
    assert ind["obitos"] is None and ind["letalidade"] is None and ind["hospitalizados"] is None
    assert ind["notificacoes"] > 0
    assert all("obitos" not in r for r in d["ano"])
    assert d["mes"] is None and d["ano"]  # contagem mensal do município fica oculta; a anual continua
    sem_mun = cliente_publico.get("/api/visao?agravo=ACBI&contagem=todas").json()
    assert isinstance(sem_mun["mes"], list) and sem_mun["mes"]


def test_publico_estado_mostra_obitos(cliente_publico):
    ind = cliente_publico.get("/api/visao?agravo=ACBI&contagem=todas").json()["indicadores"]
    assert ind["obitos"] is not None


def test_publico_municipio_perfil_sem_evolucao(cliente_publico, municipio):
    d = cliente_publico.get(f"/api/perfil?agravo=ACBI&contagem=todas&mun={municipio}").json()
    assert d["evolucao"] is None and d["hospitalizado"] is None
    assert d["raca"] is not None


def test_publico_municipio_variavel_sensivel_escondida(cliente_publico, municipio):
    from sinan.api import servicos
    lista = cliente_publico.get("/api/variaveis?agravo=ACBI").json()
    sens = next(v for v in lista if v["campo"] in servicos.CAMPOS_SENSIVEIS)
    comum = next(v for v in lista if v["campo"] not in servicos.CAMPOS_SENSIVEIS)
    d = cliente_publico.get(f"/api/variavel?agravo=ACBI&contagem=todas&mun={municipio}&id={sens['id']}").json()
    assert d["valores"] == [] and "privacidade" in d["aviso"]
    assert cliente_publico.get(f"/api/variavel?agravo=ACBI&contagem=todas&mun={municipio}&id={comum['id']}").json()["valores"]
    assert cliente_publico.get(f"/api/variavel?agravo=ACBI&contagem=todas&id={sens['id']}").json()["valores"]


def test_publico_tabela_de_municipios_sem_obitos(cliente_publico):
    linhas = cliente_publico.get("/api/mapa?agravo=ACBI&contagem=todas").json()["municipios"]
    assert linhas and all("obitos" not in r for r in linhas)
    csv = cliente_publico.get("/api/exportar?agravo=ACBI&formato=municipios").content.decode("utf-8-sig")
    assert "Óbitos" not in csv.splitlines()[0]


def test_local_municipio_continua_com_tudo(cliente, municipio):
    d = cliente.get(f"/api/perfil?agravo=ACBI&contagem=todas&mun={municipio}").json()
    assert d["evolucao"] is not None and d["indicadores"]["obitos"] is not None
    assert "obitos" in cliente.get("/api/mapa?agravo=ACBI&contagem=todas").json()["municipios"][0]


@pytest.fixture
def cliente_publico_com_srag(dados_com_srag, monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", DOMINIO)
    with TestClient(criar_app(), base_url=f"https://{DOMINIO}") as c:
        yield c


SO_NO_COMPUTADOR = "Síndrome respiratória aguda grave (SRAG) só está disponível no painel instalado no computador."


def test_publico_esconde_srag(cliente_publico_com_srag):
    c = cliente_publico_com_srag
    meta = c.get("/api/meta").json()
    assert "SRAG" not in [a["codigo"] for a in meta["agravos"]]
    assert meta["atualizado_em"] == ""  # nem a data de processamento do SRAG aparece
    for rota in ("visao", "mapa", "perfil", "variaveis", "variavel?id=0"):
        sep = "&" if "?" in rota else "?"
        r = c.get(f"/api/{rota}{sep}agravo=SRAG")
        assert r.status_code == 400, rota
        assert r.json()["erro"] == SO_NO_COMPUTADOR, rota


def test_local_mostra_srag(cliente_local_com_srag):
    c = cliente_local_com_srag
    assert "SRAG" in [a["codigo"] for a in c.get("/api/meta").json()["agravos"]]
    assert c.get("/api/visao?agravo=SRAG").status_code == 200


def test_publico_qualidade_com_municipio(cliente_publico, municipio):
    geral = cliente_publico.get("/api/qualidade?agravo=ACBI").json()
    d = cliente_publico.get(f"/api/qualidade?agravo=ACBI&mun={municipio}").json()
    visao = cliente_publico.get(f"/api/visao?agravo=ACBI&contagem=todas&mun={municipio}").json()
    assert d["notificacoes"] == visao["indicadores"]["notificacoes"] < geral["notificacoes"]
    assert d["referencia"] == geral["referencia"] and len(d["prazos"]) == 4


def test_visao_publico_com_municipio_oculta_a_curva_semanal(cliente_publico, municipio):
    d = cliente_publico.get("/api/visao", params={"agravo": "ACBI", "mun": municipio}).json()
    assert d["semana"] is None and d["canal"] is None and d["contagens_ocultas"] is True
    assert d["ano"]  # os outros gráficos continuam


def test_visao_publico_sem_municipio_mostra_a_curva(cliente_publico):
    d = cliente_publico.get("/api/visao", params={"agravo": "ACBI"}).json()
    assert d["semana"] and d["contagens_ocultas"] is False


def test_mapa_publico_nao_mostra_contagem_semanal(cliente_publico, monkeypatch):
    from sinan.api import cache, servicos
    cod = cliente_publico.get("/api/mapa?agravo=ACBI").json()["municipios"][0]["cod6"]
    cache.limpar()
    monkeypatch.setattr(servicos, "alerta_municipios", _alerta_falso(cod))
    d = cliente_publico.get("/api/mapa", params={"agravo": "ACBI"}).json()
    cache.limpar()
    assert d["contagens_ocultas"] is True
    assert all(m["casos_semana"] is None and m["esperado_ate"] is None and m.get("q1") is None
               for m in d["municipios"])
    assert any(m["alerta"] == "acima" for m in d["municipios"])


# ---------------------------------------------------------------- exige atenção
CHAVES_ITEM = {"agravo", "nome", "semana", "estado", "motivo_historico", "casos", "esperado_ate", "faixa_zero",
               "municipios_acima", "em_aberto_60", "arquivo"}


@pytest.mark.usefixtures("cache_limpo")
def test_atencao_publico_com_municipio_sem_sensiveis(cliente_publico, municipio):
    import json
    r = cliente_publico.get(f"/api/atencao?agravo=ACBI&mun={municipio}")
    assert r.status_code == 200, r.text
    d = r.json()
    assert "obito" not in json.dumps(d).lower()
    assert d["itens"] and all(set(i) == CHAVES_ITEM for i in d["itens"])


@pytest.mark.usefixtures("cache_limpo")
def test_atencao_publico_sem_srag(cliente_publico, monkeypatch):
    from sinan import consultas as cq
    monkeypatch.setattr(cq, "agravos_disponiveis", lambda: ["ACBI", "SRAG"])
    r = cliente_publico.get("/api/atencao?agravo=ACBI")
    assert r.status_code == 200, r.text
    assert [i["agravo"] for i in r.json()["itens"]] == ["ACBI"]


def _dois_acima(monkeypatch):
    from tests.test_atencao import simular
    muns = [("140010", 9, 1.0, "acima"), ("140002", 2, 1.0, "acima")]
    simular(monkeypatch, {"DENG": {"casos": 6, "muns": muns}, "HANS": {"casos": 50, "muns": muns}})


@pytest.mark.usefixtures("cache_limpo")
def test_atencao_publico_ordem_nao_entrega_numeros(cliente_publico, municipio, monkeypatch):
    _dois_acima(monkeypatch)
    d = cliente_publico.get(f"/api/atencao?agravo=ACBI&mun={municipio}").json()
    assert [(i["agravo"], i["estado"]) for i in d["itens"]] == [("DENG", "acima"), ("HANS", "acima")]
    assert all([m["cod6"] for m in i["municipios_acima"]] == ["140002", "140010"] for i in d["itens"])


@pytest.mark.usefixtures("cache_limpo")
def test_atencao_publico_oculta_contagens_municipais(cliente_publico, municipio, monkeypatch):
    _dois_acima(monkeypatch)
    d = cliente_publico.get("/api/atencao?agravo=ACBI").json()
    assert d["contagens_ocultas"] is True
    i = next(i for i in d["itens"] if i["agravo"] == "HANS")
    assert i["casos"] == 50 and i["esperado_ate"] == 5.0 and i["em_aberto_60"] == 2  # sem município: o total fica
    assert all(m["casos_semana"] is None and m["esperado_ate"] is None and m["faixa_zero"] is False
               for m in i["municipios_acima"])
    d = cliente_publico.get(f"/api/atencao?agravo=ACBI&mun={municipio}").json()
    for i in d["itens"]:
        assert i["casos"] is None and i["esperado_ate"] is None and i["em_aberto_60"] is None
        assert i["estado"] == "acima" and i["faixa_zero"] is False


@pytest.mark.usefixtures("cache_limpo")
def test_atencao_publico_mostra_a_data_do_arquivo(cliente_publico, municipio, monkeypatch):
    from sinan import processar
    _dois_acima(monkeypatch)
    monkeypatch.setattr(processar, "ler_inventario", lambda: {
        f"{a}_2026": {"agravo": a, "ano": 2026, "data_ftp": "05-12-26 03:32PM"} for a in ("DENG", "HANS")})
    for recorte in ("", f"&mun={municipio}"):
        itens = cliente_publico.get(f"/api/atencao?agravo=ACBI{recorte}").json()["itens"]
        assert [i["arquivo"] for i in itens] == [{"ano": 2026, "data": "2026-05-12"}] * 2


@pytest.mark.usefixtures("cache_limpo")
def test_atencao_publico_municipio_oculta_pendencias_sem_historico(cliente_publico, municipio, monkeypatch):
    from tests.test_atencao import simular
    simular(monkeypatch, {"DENG": {"canal": "sem_cobertura", "em_aberto": 7}})
    d = cliente_publico.get(f"/api/atencao?agravo=ACBI&mun={municipio}").json()
    assert next(i for i in d["itens"] if i["agravo"] == "DENG")["em_aberto_60"] is None
    d = cliente_publico.get("/api/atencao?agravo=ACBI").json()
    assert next(i for i in d["itens"] if i["agravo"] == "DENG")["em_aberto_60"] == 7


def test_publico_com_municipio_sem_variacao(cliente_publico, municipio, monkeypatch):
    from sinan.api import cache, servicos
    v = {"ano": 2006, "ano_anterior": 2005, "semana": 53, "notificacoes": 10.0, "confirmados": 5.0, "obitos": 1.0}
    monkeypatch.setattr(servicos, "variacao_ano_anterior", lambda f, area: v)
    cache.limpar()
    try:
        for rota in ("visao", "mapa", "perfil"):
            sem = cliente_publico.get(f"/api/{rota}", params={"agravo": "ACBI"}).json()["indicadores"]
            com = cliente_publico.get(f"/api/{rota}", params={"agravo": "ACBI", "mun": municipio}).json()["indicadores"]
            assert sem["variacao"] == {**v, "obitos": None}  # a dos óbitos não sai no site publicado
            assert com["variacao"] is None  # a variação das semanas recalcularia a contagem parcial
    finally:
        cache.limpar()


# ---------------------------------------------------------------- regional de saúde: a tela manda a lista de municípios
@pytest.fixture
def municipios_da_regional(cliente_publico):
    """Os municípios da regional com mais municípios na amostra (vão juntos em ``mun``)."""
    muns = cliente_publico.get("/api/meta").json()["municipios"]
    contagem: dict[str, list[str]] = {}
    for m in muns:
        contagem.setdefault(m["regional_cod"], []).append(m["cod6"])
    return ",".join(max(contagem.values(), key=len))


def test_publico_regional_esconde_o_que_e_sensivel(cliente_publico, municipios_da_regional):
    from sinan.api import servicos
    q = f"agravo=ACBI&contagem=todas&mun={municipios_da_regional}"
    visao = cliente_publico.get(f"/api/visao?{q}").json()
    assert visao["semana"] is None and visao["mes"] is None and visao["canal"] is None
    assert visao["indicadores"]["obitos"] is None
    perfil = cliente_publico.get(f"/api/perfil?{q}").json()
    assert perfil["evolucao"] is None and perfil["hospitalizado"] is None
    sens = next(v for v in cliente_publico.get("/api/variaveis?agravo=ACBI").json() if v["campo"] in servicos.CAMPOS_SENSIVEIS)
    assert cliente_publico.get(f"/api/variavel?{q}&id={sens['id']}").json()["valores"] == []
    linhas = cliente_publico.get(f"/api/mapa?{q}").json()["municipios"]
    assert len(linhas) > 1 and all("obitos" not in r for r in linhas)
    csv = cliente_publico.get(f"/api/exportar?{q}&formato=municipios").content.decode("utf-8-sig")
    assert "Óbitos" not in csv.splitlines()[0]


# ---------------------------------------------------------------- óbitos em investigação (N26)
@pytest.fixture
def publico_dengue(dados_dengue, monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", DOMINIO)
    with TestClient(criar_app(), base_url=f"https://{DOMINIO}") as c:
        yield c


def test_publico_municipio_sem_obitos_em_investigacao(publico_dengue):
    for rota in ("visao", "mapa", "perfil"):
        ind = publico_dengue.get(f"/api/{rota}?agravo=DENG&ini=2024&fim=2024&mun=140010").json()["indicadores"]
        assert ind["obitos_investigacao"] is None, rota
        assert ind["notificacoes"] == 7
    csv = publico_dengue.get("/api/exportar?agravo=DENG&ini=2024&fim=2024&formato=municipios&mun=140010").content
    assert "investiga" not in csv.decode("utf-8-sig").lower()


def test_publico_estado_mostra_obitos_em_investigacao(publico_dengue):
    ind = publico_dengue.get("/api/visao?agravo=DENG&ini=2024&fim=2024").json()["indicadores"]
    assert ind["obitos_investigacao"] is None  # 3 fichas: abaixo de 5 o número não sai, só o aviso
    assert ind["ocultos"]["obitos_investigacao"] in ("menos de 5", "não mostrado")


def test_local_municipio_mostra_obitos_em_investigacao(dados_dengue):
    from starlette.testclient import TestClient as Cliente

    from sinan.api import app
    with Cliente(app, base_url="http://localhost:8501") as c:
        ind = c.get("/api/visao?agravo=DENG&ini=2024&fim=2024&mun=140010").json()["indicadores"]
    assert ind["obitos_investigacao"] == 3


def test_agravo_sem_a_categoria_nao_mostra_zero(cliente):
    assert cliente.get("/api/visao?agravo=ACBI&contagem=todas").json()["indicadores"]["obitos_investigacao"] is None


# ---------------------------------------------------------------- contagens de 1 a 4 no recorte estadual (ISSUE #53)
def _gravar_dengue(raiz, fichas: list[tuple[int, dict]]):
    """DENG_2024 de RR com fichas inventadas: (quantas, campos diferentes do padrão)."""
    import pandas as pd

    from sinan import agravos as cat
    from sinan import processar
    from sinan.api import cache
    padrao = {"DT_NOTIFIC": "20240110", "DT_SIN_PRI": "20240108", "SG_UF": "14", "SG_UF_NOT": "14", "ID_MN_RESI": "140010",
              "ID_MUNICIP": "140010", "NU_IDADE_N": "4030", "CLASSI_FIN": "10", "EVOLUCAO": "1", "CS_SEXO": "F",
              "HOSPITALIZ": "2", "CS_GESTANT": "5"}
    df = pd.DataFrame([{**padrao, **campos} for n, campos in fichas for _ in range(n)])
    pq = pd.concat([df, processar.derivar(df, cat.obter("DENG"), 2024)], axis=1)
    pq.to_parquet(raiz / "parquet" / "DENG" / "DENG_2024.parquet")
    cache.limpar()


# cura 40, não informado 12, óbito 3; hospitalizado Sim 2, Não 45, sem resposta 8; gestante 1º tri 1, 2º tri 4, 3º tri 6
PEQUENOS = [(24, {}), (6, {"HOSPITALIZ": "9"}), (6, {"CS_GESTANT": "3"}), (4, {"CS_GESTANT": "2"}),
            (12, {"EVOLUCAO": "9"}), (2, {"EVOLUCAO": "2", "HOSPITALIZ": "9"}), (1, {"EVOLUCAO": "2", "CS_GESTANT": "1"})]
DENGUE = "agravo=DENG&ini=2024&fim=2024"


def _quadro(linhas):
    return {r["valor"]: r.get("oculto", r["casos"]) for r in linhas}


def _variavel(c, campo, q=DENGUE):
    vid = next(v["id"] for v in c.get("/api/variaveis?agravo=DENG").json() if v["campo"] == campo)
    return c.get(f"/api/variavel?{q}&id={vid}").json()


def test_publico_estado_corta_obitos_e_esconde_o_complemento(publico_dengue, dados_dengue):
    _gravar_dengue(dados_dengue, PEQUENOS)
    d = publico_dengue.get(f"/api/perfil?{DENGUE}").json()
    assert _quadro(d["evolucao"]) == {"Cura": 40, "Não informado": "não mostrado", "Óbito pelo agravo notificado": "menos de 5"}
    for rota in ("visao", "mapa", "perfil"):
        ind = publico_dengue.get(f"/api/{rota}?{DENGUE}").json()["indicadores"]
        assert ind["obitos"] is None and ind["letalidade"] is None, rota
        assert ind["ocultos"] == {"obitos": "menos de 5", "letalidade": "não mostrado"}, rota
        assert ind["obitos_investigacao"] == 0 and ind["confirmados"] == 55, rota
    assert all("obitos" not in a for a in publico_dengue.get(f"/api/visao?{DENGUE}").json()["ano"])
    v = _variavel(publico_dengue, "EVOLUCAO")
    assert _quadro(v["valores"]) == _quadro(d["evolucao"]) and v["total"] == 55  # o mesmo número, a mesma resposta


def test_publico_estado_hospitalizacao_sem_a_base(publico_dengue, dados_dengue):
    fichas = [(40, {}), (8, {"HOSPITALIZ": "9"}), (2, {"HOSPITALIZ": "1"})]
    _gravar_dengue(dados_dengue, fichas)
    d = publico_dengue.get(f"/api/perfil?{DENGUE}").json()
    assert _quadro(d["hospitalizado"]) == {"Não": 40, "Não informado": "não mostrado", "Sim": "menos de 5"}
    ind = d["indicadores"]
    assert ind["hospitalizados"] is None and ind["hosp_informado"] is None
    assert ind["ocultos"] == {"hospitalizados": "menos de 5"}
    # "Não" pequeno: Sim + Não menos Sim o entregaria
    _gravar_dengue(dados_dengue, [(40, {"HOSPITALIZ": "1"}), (8, {"HOSPITALIZ": "9"}), (2, {})])
    ind = publico_dengue.get(f"/api/perfil?{DENGUE}").json()["indicadores"]
    assert ind["hospitalizados"] == 40 and ind["hosp_informado"] is None


def test_publico_obito_escondido_como_complemento_nao_sai_no_indicador(publico_dengue, dados_dengue):
    _gravar_dengue(dados_dengue, [(60, {}), (30, {"EVOLUCAO": "9"}), (10, {"EVOLUCAO": "2"}), (2, {"EVOLUCAO": "3"})])
    for contagem in ("confirmados", "provaveis", "todas"):
        d = publico_dengue.get(f"/api/perfil?{DENGUE}&contagem={contagem}").json()
        assert _quadro(d["evolucao"])["Óbito pelo agravo notificado"] == "não mostrado"
        assert d["indicadores"]["ocultos"]["obitos"] == "não mostrado" and d["indicadores"]["obitos"] is None


def test_publico_indicador_segue_o_quadro_da_contagem_escolhida(publico_dengue, dados_dengue):
    # entre os confirmados nada é pequeno; em "todas" (com 1 óbito por outra causa em aberto) os óbitos são complemento
    _gravar_dengue(dados_dengue, [(60, {}), (30, {"EVOLUCAO": "9"}), (10, {"EVOLUCAO": "2"}),
                                  (1, {"EVOLUCAO": "3", "CLASSI_FIN": "8"})])
    todas = publico_dengue.get(f"/api/perfil?{DENGUE}&contagem=todas").json()["evolucao"]
    assert _quadro(todas)["Óbito pelo agravo notificado"] == "não mostrado"
    assert publico_dengue.get(f"/api/visao?{DENGUE}&contagem=todas").json()["indicadores"]["obitos"] is None
    d = publico_dengue.get(f"/api/perfil?{DENGUE}").json()  # indicador e quadro da mesma tela não se contradizem
    assert _quadro(d["evolucao"])["Óbito pelo agravo notificado"] == d["indicadores"]["obitos"] == 10


def test_publico_indicador_e_quadro_nao_se_subtraem(publico_dengue, dados_dengue):
    # em "todas", o quadro conta os inconclusivos e o indicador só os confirmados: 12 - 10 = 2 óbitos entre os primeiros
    _gravar_dengue(dados_dengue, [(60, {}), (30, {"CLASSI_FIN": "8"}), (10, {"EVOLUCAO": "2", "HOSPITALIZ": "1"}),
                                  (2, {"EVOLUCAO": "2", "HOSPITALIZ": "1", "CLASSI_FIN": "8"})])
    d = publico_dengue.get(f"/api/perfil?{DENGUE}&contagem=todas").json()
    assert _quadro(d["evolucao"])["Óbito pelo agravo notificado"] == 12 and _quadro(d["hospitalizado"])["Sim"] == 12
    ind = d["indicadores"]
    assert ind["obitos"] is None and ind["letalidade"] is None and ind["hospitalizados"] is None
    assert ind["ocultos"] == dict.fromkeys(("obitos", "letalidade", "hospitalizados"), "não mostrado")
    # agora a diferença pequena está no "Não": a base (Sim + Não) a entregaria
    _gravar_dengue(dados_dengue, [(60, {}), (2, {"CLASSI_FIN": "8"}), (10, {"HOSPITALIZ": "1"}),
                                  (10, {"HOSPITALIZ": "1", "CLASSI_FIN": "8"})])
    ind = publico_dengue.get(f"/api/perfil?{DENGUE}&contagem=todas").json()["indicadores"]
    assert ind["hospitalizados"] == 10 and ind["hosp_informado"] is None


def test_publico_numeros_grandes_e_zero_continuam_exatos(publico_dengue, dados_dengue):
    _gravar_dengue(dados_dengue, [(60, {}), (30, {"EVOLUCAO": "9"}), (10, {"EVOLUCAO": "2", "HOSPITALIZ": "1"})])
    d = publico_dengue.get(f"/api/perfil?{DENGUE}").json()
    assert _quadro(d["evolucao"]) == {"Cura": 60, "Não informado": 30, "Óbito pelo agravo notificado": 10}
    ind = d["indicadores"]
    assert ind["obitos"] == 10 and ind["letalidade"] == 10 and ind["hospitalizados"] == 10 and ind["ocultos"] == {}
    _gravar_dengue(dados_dengue, [(60, {})])
    ind = publico_dengue.get(f"/api/visao?{DENGUE}").json()["indicadores"]
    assert ind["obitos"] == 0 and ind["letalidade"] == 0 and ind["ocultos"] == {}


def test_publico_total_pequeno_nao_mostra_nem_o_zero(publico_dengue, dados_dengue):
    for fichas in ([(3, {})], [(2, {}), (1, {"EVOLUCAO": "2"})]):
        _gravar_dengue(dados_dengue, fichas)
        d = publico_dengue.get(f"/api/perfil?{DENGUE}").json()
        assert d["evolucao"] is None and d["raca"] is not None
        assert d["indicadores"]["obitos"] is None and d["indicadores"]["ocultos"]["obitos"] == "não mostrado"
        v = _variavel(publico_dengue, "EVOLUCAO")
        assert v["valores"] == [] and "poucos casos" in v["aviso"] and "total" not in v


def test_publico_gestante_cortada_na_ordem_da_ficha(publico_dengue, dados_dengue):
    _gravar_dengue(dados_dengue, PEQUENOS)
    v = _variavel(publico_dengue, "CS_GESTANT")
    q = _quadro(v["valores"])
    assert list(q.values()) == ["menos de 5", "menos de 5", 6, 44] and v["total"] == 55


def test_publico_variacao_dos_obitos_nao_sai(publico_dengue, dados_dengue, monkeypatch):
    from sinan.api import servicos
    v = {"ano": 2024, "ano_anterior": 2023, "semana": 53, "notificacoes": 10.0, "confirmados": 5.0, "obitos": -50.0}
    monkeypatch.setattr(servicos, "variacao_ano_anterior", lambda f, area: v)
    _gravar_dengue(dados_dengue, [(60, {}), (10, {"EVOLUCAO": "2"})])
    ind = publico_dengue.get(f"/api/visao?{DENGUE}").json()["indicadores"]
    assert ind["obitos"] == 10 and ind["variacao"] == {**v, "obitos": None}


def test_publico_nenhuma_rota_entrega_contagem_pequena_sensivel(publico_dengue, dados_dengue):
    """Percorre todas as rotas do modo publicado: rota nova sem caso aqui faz o teste falhar."""
    from sinan.api import servicos
    _gravar_dengue(dados_dengue, PEQUENOS)
    pedidos = {"/api/meta": [""], "/api/geo": ["?ufs=RR"], "/api/variaveis": ["?agravo=DENG"], "/api/registros": [f"?{DENGUE}"],
               "/api/variavel": [], **{f"/api/{r}": [f"?{DENGUE}&contagem={c}" for c in ("confirmados", "provaveis", "todas")]
                                       for r in ("qualidade", "visao", "mapa", "perfil", "atencao")},
               "/api/exportar": [f"?{DENGUE}&formato={x}" for x in
                                 ("xlsx", "csv", "csv_completo", "municipios", "regionais", "unidades")]}
    lista = publico_dengue.get("/api/variaveis?agravo=DENG").json()
    pedidos["/api/variavel"] = [f"?{DENGUE}&id={v['id']}" for v in lista if v["campo"] in servicos.CAMPOS_SENSIVEIS]
    assert len(pedidos["/api/variavel"]) >= 3
    assert set(publico_dengue.app.openapi()["paths"]) == set(pedidos)

    sensiveis = {"obitos", "obitos_investigacao", "letalidade", "hospitalizados", "hosp_informado", "evolucao", "hospitalizado"}

    def pequenos(o, dentro=False):
        if isinstance(o, dict):
            return [x for k, v in o.items() for x in pequenos(v, (dentro and k != "ordem") or k in sensiveis)]
        if isinstance(o, list):
            return [x for v in o for x in pequenos(v, dentro)]
        return [o] if dentro and isinstance(o, (int, float)) and 0 < o < 5 else []

    for rota, consultas in pedidos.items():
        for q in consultas:
            r = publico_dengue.get(rota + q)
            if r.status_code == 403:
                continue
            assert r.status_code == 200, (rota, q, r.text)
            if "csv" in r.headers["content-type"]:
                cab = r.content.decode("utf-8-sig").splitlines()[0].lower()
                assert not any(p in cab for p in ("óbito", "letal", "hosp", "gest", "evolu", "trabalho")), q
                continue
            assert pequenos(r.json(), rota == "/api/variavel") == [], (rota, q)


def test_local_estado_continua_exato(dados_dengue):
    from starlette.testclient import TestClient as Cliente

    from sinan.api import app
    _gravar_dengue(dados_dengue, PEQUENOS)
    with Cliente(app, base_url="http://localhost:8501") as c:
        d = c.get(f"/api/perfil?{DENGUE}").json()
        assert _quadro(d["evolucao"]) == {"Cura": 40, "Não informado": 12, "Óbito pelo agravo notificado": 3}
        assert d["indicadores"]["obitos"] == 3 and "ocultos" not in d["indicadores"]
        assert c.get(f"/api/visao?{DENGUE}").json()["ano"][0]["obitos"] == 3
        v = _variavel(c, "CS_GESTANT")
        assert sorted(r["casos"] for r in v["valores"]) == [1, 4, 6, 44] and "total" not in v


def test_campos_sensiveis_com_outro_nome():
    """Gestação, evolução, hospitalização e trabalho têm outros nomes de campo em algumas fichas: ou são sensíveis, ou
    são uma exceção explicada em docs/plans/issue-53.md."""
    import re

    from sinan import agravos as cat
    from sinan.api import servicos
    from sinan.tabnet import ler_cnv
    termos = (r"hospitaliza|hospitalar|interna[çc]|unid hosp|gesta|gravidez|abort|[óo]bito|morte|necr[óo]ps|relac trab|acid trab"
              r"|\bCAT\b")
    fora = {(a, v.campo) for a in cat.AGRAVOS for v in servicos.variaveis_da_ficha(a)
            if not servicos.sensivel(a, v.campo) and re.search(termos, " ".join([v.rotulo, *ler_cnv(v.cnv).rotulos]), re.I)}
    do_trabalho = ("ACBI", "ACGR", "CANC", "DERM", "LER", "LERD", "MENT", "PAIR", "PNEU")  # todo caso já é do trabalho
    assert fora == {("TETN", "NU_GESTA"), *((a, "CAT") for a in do_trabalho)}
    # material anatomopatológico (cérebro, medula, intestino) na paralisia flácida: colhido depois da morte
    assert all(servicos.sensivel("PFAN", c) for c in ("LAB_CELEBR", "LAB_MEDULA", "LAB_INTEST"))


def test_campos_sensiveis_so_em_alguns_agravos():
    from sinan import agravos as cat
    from sinan.api import servicos
    so_neles = {(a, v.campo) for a in cat.AGRAVOS.keys() - cat.TOTAL_PROTEGIDO for v in servicos.variaveis_da_ficha(a)
                if servicos.sensivel(a, v.campo) and v.campo not in servicos.CAMPOS_SENSIVEIS}
    assert so_neles == {("DIFT", "CRITERIO"), ("PFAN", "CRITERIO"), ("RAIV", "CRITERIO"), ("TETA", "TP_ORIGEM"),
                        ("TETN", "CS_ORIGEM"), ("TUBE", "TRATAMENTO"), ("IEXO", "CAT"), ("IEXO", "LOC_EXPO"),
                        ("BOTU", "STVENTILA"), ("HANT", "TRA_MECANI"), ("VIOL", "REL_PATRAO"), ("VIOL", "VIOL_INFAN")}


def _gravar(raiz, agravo, campo, codigos: dict[str, int]):
    """Fichas inventadas de um agravo em RR, 2024, com ``campo`` igual a cada código, n vezes."""
    import pandas as pd

    from sinan import agravos as cat
    from sinan import processar
    from sinan.api import cache
    df = pd.DataFrame([{"DT_NOTIFIC": "20240110", "DT_SIN_PRI": "20240108", "SG_UF": "14", "SG_UF_NOT": "14",
                        "ID_MN_RESI": "140010", "ID_MUNICIP": "140010", "NU_IDADE_N": "4030", "CLASSI_FIN": "1",
                        "EVOLUCAO": "1", "CS_SEXO": "F", campo: c} for c, n in codigos.items() for _ in range(n)])
    pasta = raiz / "parquet" / agravo
    pasta.mkdir(exist_ok=True)
    pd.concat([df, processar.derivar(df, cat.obter(agravo), 2024)], axis=1).to_parquet(pasta / f"{agravo}_2024.parquet")
    cache.limpar()


def _codigos(agravo, campo) -> tuple[str, str]:
    """(código cuja resposta cita morte, código de outra resposta), pelos rótulos oficiais."""
    import re

    import pandas as pd

    from sinan.api import servicos
    from sinan.tabnet import ler_cnv
    v = next(v for v in servicos.variaveis_da_ficha(agravo) if v.campo == campo)
    rotulos = {str(c): ler_cnv(v.cnv).mapear(pd.Series([str(c)]), v.inicio)[0] for c in range(1, 9)}
    morte = next(c for c, r in rotulos.items() if re.search("[óo]bito|morte", r, re.I))
    return morte, next(c for c in rotulos if c != morte)


@pytest.mark.parametrize("agravo, campo", [("DIFT", "CRITERIO"), ("PFAN", "CRITERIO"), ("RAIV", "CRITERIO"),
                                           ("TETA", "TP_ORIGEM"), ("TETN", "CS_ORIGEM"), ("TUBE", "TRATAMENTO")])
def test_publico_quadro_que_cita_morte_segue_a_regra(publico_dengue, dados_dengue, agravo, campo):
    from sinan.api import app
    morte, outro = _codigos(agravo, campo)
    _gravar(dados_dengue, agravo, campo, {outro: 40, "9": 12, morte: 2})
    q = f"agravo={agravo}&ini=2024&fim=2024&contagem=todas"

    def variavel(c, extra=""):
        vid = next(v["id"] for v in c.get(f"/api/variaveis?agravo={agravo}").json() if v["campo"] == campo)
        return c.get(f"/api/variavel?{q}&id={vid}{extra}").json()
    v = variavel(publico_dengue)
    textos = sorted(str(x) for x in _quadro(v["valores"]).values())
    assert textos == ["40", "menos de 5", "não mostrado"] and v["total"] == 54
    com_mun = variavel(publico_dengue, "&mun=140010")
    assert com_mun["valores"] == [] and "privacidade" in com_mun["aviso"]
    with TestClient(app, base_url="http://localhost:8501") as local:
        assert sorted(r["casos"] for r in variavel(local)["valores"]) == [2, 12, 40]
        if campo == "CRITERIO":
            assert sorted(r["casos"] for r in local.get(f"/api/perfil?{q}").json()["criterio"]) == [2, 12, 40]
    if campo == "CRITERIO":  # o mesmo quadro também sai no perfil
        assert _quadro(publico_dengue.get(f"/api/perfil?{q}").json()["criterio"]) == _quadro(v["valores"])
        assert publico_dengue.get(f"/api/perfil?{q}&mun=140010").json()["criterio"] is None


@pytest.mark.parametrize("agravo, campo", [("IEXO", "CAT"), ("IEXO", "LOC_EXPO"), ("BOTU", "STVENTILA"), ("HANT", "TRA_MECANI"),
                                           ("VIOL", "REL_PATRAO"), ("VIOL", "VIOL_INFAN"), ("TUBE", "POP_IMIG")])
def test_publico_campo_sensivel_de_uma_ficha_segue_a_regra(publico_dengue, dados_dengue, agravo, campo):
    from sinan.api import app
    _gravar(dados_dengue, agravo, campo, {"2": 40, "9": 12, "1": 2})
    vid = next(v["id"] for v in publico_dengue.get(f"/api/variaveis?agravo={agravo}").json() if v["campo"] == campo)
    url = f"/api/variavel?agravo={agravo}&ini=2024&fim=2024&contagem=todas&id={vid}"
    v = publico_dengue.get(url).json()
    assert sorted(str(x) for x in _quadro(v["valores"]).values()) == ["40", "menos de 5", "não mostrado"]
    for mun in ("140010", "140010,140045"):  # um município e uma regional, que chega como lista
        com_mun = publico_dengue.get(f"{url}&mun={mun}").json()
        assert com_mun["valores"] == [] and "privacidade" in com_mun["aviso"] and "total" not in com_mun
    with TestClient(app, base_url="http://localhost:8501") as local:
        for extra in ("", "&mun=140010"):
            assert sorted(r["casos"] for r in local.get(url + extra).json()["valores"]) == [2, 12, 40]


def test_publico_cat_no_acidente_de_trabalho_continua_exato(publico_dengue, dados_dengue):
    _gravar(dados_dengue, "ACGR", "CAT", {"1": 40, "2": 2})  # todo caso já é do trabalho
    vid = next(v["id"] for v in publico_dengue.get("/api/variaveis?agravo=ACGR").json() if v["campo"] == "CAT")
    v = publico_dengue.get(f"/api/variavel?agravo=ACGR&ini=2024&fim=2024&contagem=todas&id={vid}").json()
    assert sorted(r["casos"] for r in v["valores"]) == [2, 40]


def test_publico_criterio_da_dengue_continua_exato(publico_dengue, dados_dengue):
    _gravar_dengue(dados_dengue, [(40, {"CRITERIO": "1"}), (2, {"CRITERIO": "2"})])
    for extra in ("", "&mun=140010"):
        d = publico_dengue.get(f"/api/perfil?{DENGUE}{extra}").json()
        assert [r["casos"] for r in d["criterio"]] == [40, 2]
        v = _variavel(publico_dengue, "CRITERIO", DENGUE + extra)
        assert sorted(r["casos"] for r in v["valores"]) == [2, 40] and "total" not in v


def test_publico_zero_do_indicador_nao_revela_o_quadro(publico_dengue, dados_dengue):
    # 101 notificações, 100 confirmadas e sem óbito: o "menos de 5" do quadro só poderia ser a única não confirmada
    _gravar_dengue(dados_dengue, [(60, {}), (40, {"EVOLUCAO": "9"}),
                                  (1, {"EVOLUCAO": "2", "HOSPITALIZ": "1", "CLASSI_FIN": "8"})])
    d = publico_dengue.get(f"/api/perfil?{DENGUE}&contagem=todas").json()
    assert _quadro(d["evolucao"])["Óbito pelo agravo notificado"] == "menos de 5"
    ind = d["indicadores"]
    assert ind["obitos"] is None and ind["letalidade"] is None and ind["hospitalizados"] is None
    assert ind["hosp_informado"] is None and set(ind["ocultos"].values()) == {"não mostrado"}


def test_publico_hospitalizados_sem_resposta_entre_os_confirmados(publico_dengue, dados_dengue):
    # nenhum dos 60 confirmados tem resposta: o zero diria que o "menos de 5" do quadro é a única não confirmada
    _gravar_dengue(dados_dengue, [(60, {"HOSPITALIZ": "9"}), (1, {"HOSPITALIZ": "1", "CLASSI_FIN": "8"})])
    ind = publico_dengue.get(f"/api/perfil?{DENGUE}&contagem=todas").json()["indicadores"]
    assert ind["hospitalizados"] is None and ind["hosp_informado"] is None
    assert ind["ocultos"]["hospitalizados"] == "não mostrado"


def test_publico_obitos_em_investigacao_comparados_com_os_provaveis(publico_dengue, dados_dengue):
    # o quadro (confirmados) mostra 10 e o indicador (prováveis) mostraria 12: sairiam os 2 não confirmados
    _gravar_dengue(dados_dengue, [(60, {}), (20, {"CLASSI_FIN": "8"}), (10, {"EVOLUCAO": "4"}),
                                  (2, {"EVOLUCAO": "4", "CLASSI_FIN": "8"})])
    d = publico_dengue.get(f"/api/perfil?{DENGUE}").json()
    assert _quadro(d["evolucao"])["Óbito em investigação"] == 10
    assert d["indicadores"]["obitos_investigacao"] is None
    assert d["indicadores"]["ocultos"] == {"obitos_investigacao": "não mostrado"}


def test_publico_quadro_e_indicador_juntos_nunca_tem_uma_so_solucao(monkeypatch):
    """Força bruta com a contagem "todas": quem vê os dois totais, o quadro e os óbitos entre os confirmados ainda fica
    com pelo menos 2 valores para cada "menos de 5"."""
    from collections import defaultdict
    from itertools import product

    from sinan import consultas as cq
    from sinan.api import servicos
    from sinan.api.filtros import Contexto
    obito, cura = "Óbito pelo agravo notificado", "Cura"
    ctx = Contexto(cq.Filtro("DENG", 2024, 2024, contagem="todas"), ("RR",), True)
    agora = {}
    monkeypatch.setattr(servicos, "contagem", lambda f, coluna: [
        {"valor": v, "casos": n} for v, n in agora[f.contagem].items() if n])
    vistos = defaultdict(list)
    for conf, resto in product(range(26), range(12)):
        for o, r in product(range(conf + 1), range(resto + 1)):  # óbitos entre os confirmados e entre os outros
            agora = {"confirmados": {obito: o, cura: conf - o}, "todas": {obito: o + r, cura: conf + resto - o - r}}
            agora["provaveis"] = agora["todas"]
            ind = servicos.proteger_indicadores(ctx, {"obitos": o, "obitos_investigacao": None, "letalidade": 0.0,
                                                      "hosp_informado": 0, "variacao": None})
            q = servicos.quadro_sensivel(ctx, servicos.contagem(ctx.filtro, ""))
            q = None if q is None else tuple(sorted(_quadro(q).items()))
            vistos[conf, resto, q, ind["obitos"], ind["ocultos"].get("obitos")].append((o, o + r))
    for (*totais, q, _, texto), sol in vistos.items():
        if texto == "menos de 5":
            assert len({o for o, _ in sol}) > 1, (totais, q, sol)
        if q and dict(q).get(obito) == "menos de 5":
            assert len({todos for _, todos in sol}) > 1, (totais, q, sol)


# ---------------------------------------------------------------- UF de um só município: o DF é Brasília (ISSUE #109)
BRASILIA = {"SG_UF": "53", "SG_UF_NOT": "53", "ID_MN_RESI": "530010", "ID_MUNICIP": "530010"}
ROTAS_109 = ("visao", "mapa", "perfil", "atencao", "variavel")


def gravar_df(raiz, ufs: list[str]):
    """Dengue 2024 fictícia de Brasília (e de Boa Vista, se RR estiver em ``ufs``), com ``ufs`` como base do painel."""
    _gravar_dengue(raiz, [(n, {**c, **BRASILIA}) for n, c in PEQUENOS] + (PEQUENOS if "RR" in ufs else []))
    config.salvar_config({**config.carregar_config(), "ufs": ufs})


def _restrito(c, extra: str) -> bool:
    d = c.get(f"/api/visao?{DENGUE}{extra}").json()
    assert d["contagens_ocultas"] == (d["semana"] is None) == (d["mes"] is None)
    return d["contagens_ocultas"]


@pytest.mark.parametrize("ufs, extra", [
    (["DF", "RR"], "&ufs=DF"), (["BR"], "&ufs=DF"), (["DF", "RR"], "&ufs=DF,DF"), (["DF", "RR"], "&ufs=DF,ZZ"),
    (["DF"], "&ufs=DF"), (["DF"], ""), (["DF"], "&ufs=DF,RR"), (["RR"], "&ufs=DF"),
    (["DF", "RR"], "&ufs=DF&local=not")])
def test_publico_df_segue_a_regra_do_municipio(publico_dengue, dados_dengue, ufs, extra):
    gravar_df(dados_dengue, ufs)
    assert _restrito(publico_dengue, extra)
    d = publico_dengue.get(f"/api/perfil?{DENGUE}{extra}").json()
    assert d["evolucao"] is None and d["hospitalizado"] is None and d["indicadores"]["obitos"] is None
    assert _variavel(publico_dengue, "CS_GESTANT", DENGUE + extra)["valores"] == []


def test_publico_df_responde_o_mesmo_que_brasilia(publico_dengue, dados_dengue):
    gravar_df(dados_dengue, ["DF", "RR"])
    for rota in ROTAS_109:
        df, brasilia = (publico_dengue.get(f"/api/{rota}?{DENGUE}&{r}").json() for r in ("ufs=DF", "mun=530010"))
        if rota == "mapa":  # a tabela difere só na regional e na incidência suavizada, que não são sensíveis
            df, brasilia = df["indicadores"], brasilia["indicadores"]
        assert df == brasilia, rota


def test_publico_atencao_do_df_sem_numeros(publico_dengue, dados_dengue, monkeypatch):
    from tests.test_atencao import simular

    gravar_df(dados_dengue, ["DF", "RR"])
    simular(monkeypatch, {"DENG": {"casos": 9}})  # as fichas fictícias não têm histórico: os números já sairiam vazios

    def numeros(ufs):
        (i,) = publico_dengue.get(f"/api/atencao?{DENGUE}&ufs={ufs}").json()["itens"]
        assert i["estado"] == "acima"  # o nível continua à mostra
        return i["casos"], i["esperado_ate"], i["em_aberto_60"]
    assert numeros("DF") == (None, None, None)
    assert numeros("DF,RR") == (9, 5.0, 2)


@pytest.mark.parametrize("ufs, extra", [
    (["DF", "RR"], ""), (["DF", "RR"], "&ufs=DF,RR"), (["DF", "RR"], "&ufs=RR"), (["BR"], "")])
def test_publico_outros_recortes_continuam_estaduais(publico_dengue, dados_dengue, ufs, extra):
    gravar_df(dados_dengue, ufs)
    assert not _restrito(publico_dengue, extra)


def test_local_df_continua_com_tudo(dados_dengue):
    from sinan.api import app

    gravar_df(dados_dengue, ["DF"])
    with TestClient(app, base_url="http://localhost:8501") as c:
        assert not _restrito(c, "&ufs=DF")
        assert c.get(f"/api/visao?{DENGUE}&ufs=DF").json()["indicadores"]["obitos"] == 3
