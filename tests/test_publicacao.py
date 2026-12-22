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
               "municipios_acima", "em_aberto_60"}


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
            assert sem["variacao"] == v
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
    assert ind["obitos_investigacao"] == 3


def test_local_municipio_mostra_obitos_em_investigacao(dados_dengue):
    from starlette.testclient import TestClient as Cliente

    from sinan.api import app
    with Cliente(app, base_url="http://localhost:8501") as c:
        ind = c.get("/api/visao?agravo=DENG&ini=2024&fim=2024&mun=140010").json()["indicadores"]
    assert ind["obitos_investigacao"] == 3


def test_agravo_sem_a_categoria_nao_mostra_zero(cliente):
    assert cliente.get("/api/visao?agravo=ACBI&contagem=todas").json()["indicadores"]["obitos_investigacao"] is None
