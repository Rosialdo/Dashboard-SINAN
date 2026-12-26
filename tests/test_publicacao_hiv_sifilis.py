"""Site publicado: em HIV, aids e sífilis, nenhum total de 1 a 4 casos por município sai do servidor nem dá para calcular
(ISSUE #125). Fichas inventadas."""

import csv
import io
import itertools
import json

import pandas as pd
import pytest
from starlette.testclient import TestClient

from sinan import agravos as cat
from sinan import config, processar
from sinan import consultas as cq
from sinan.api import app, cache, criar_app, servicos
from tests.test_publicacao import DOMINIO

AGRAVOS = sorted(cat.TOTAL_PROTEGIDO)
ANOS = range(2016, 2025)
BV, PACARAIMA, BONFIM, CARACARAI = "140010", "140045", "140015", "140020"  # quatro municípios de RR
PADRAO = {"SG_UF": "14", "ID_MN_RESI": BV, "NU_IDADE_N": "4030", "CS_SEXO": "F", "CLASSI_FIN": "1", "EVOLUCAO": "1",
          "CS_RACA": "4", "CS_GESTANT": "5", "CS_ESCOL_N": "5", "ID_UNIDADE": "1", "DT_ENCERRA": None}


def ficha(mun, n=1, ano=2024, **campos):
    dia = f"{ano}0610"
    return [{**PADRAO, "DT_NOTIFIC": dia, "DT_SIN_PRI": dia, "DT_DIAG": dia, "DT_DIGITA": dia, "ID_MN_RESI": mun,
             "SG_UF": mun[:2], "ID_MUNICIP": mun, "SG_UF_NOT": mun[:2], "_ano": ano, **campos}] * n


def gravar(raiz, fichas, agravos=AGRAVOS, ufs=("RR",)):
    config.salvar_config({**config.carregar_config(), "ufs": list(ufs)})
    inv = {}
    df = pd.DataFrame(fichas)
    for a, ano in itertools.product(agravos, ANOS):
        parte = df[df["_ano"] == ano].drop(columns="_ano").reset_index(drop=True)
        pasta = raiz / "parquet" / a
        pasta.mkdir(parents=True, exist_ok=True)
        pd.concat([parte, processar.derivar(parte, cat.obter(a), ano)], axis=1).to_parquet(pasta / f"{a}_{ano}.parquet")
        inv[f"{a}_{ano}"] = {"agravo": a, "ano": ano, "ufs": list(ufs), "registros": len(parte), "data_ftp": "06-25-24"}
    config_inv = raiz / "inventario.json"
    config_inv.write_text(json.dumps(inv), encoding="utf-8")
    cache.limpar()


# o estado inteiro: Boa Vista grande, Bonfim médio, Pacaraima com 3 e Caracaraí com 2 em 2024; o histórico só em Boa Vista
def estado(pacaraima=3, caracarai=2):
    return ([f for ano in ANOS for f in ficha(BV, 20, ano)] + ficha(BV, 15, CS_SEXO="M") + ficha(BONFIM, 9)
            + ficha(PACARAIMA, pacaraima) + ficha(CARACARAI, caracarai))


@pytest.fixture
def publico(dados_srag, monkeypatch):
    monkeypatch.setenv("SINAN_MODO", "publico")
    monkeypatch.setenv("SINAN_HOSTS", DOMINIO)
    with TestClient(criar_app(), base_url=f"https://{DOMINIO}") as c:
        yield c


@pytest.fixture
def local(dados_srag, monkeypatch):
    monkeypatch.delenv("SINAN_MODO", raising=False)
    with TestClient(app, base_url="http://localhost:8501") as c:
        yield c


Q = "ini=2024&fim=2024"


def mapa(c, agravo="HIVA", q=Q):
    return {m["cod6"]: m for m in c.get(f"/api/mapa?agravo={agravo}&{q}").json()["municipios"]}


def visto(m):
    return m.get("oculto") or m["casos"]


@pytest.mark.parametrize("agravo", AGRAVOS)
def test_mapa_corta_o_total_e_esconde_o_complemento(publico, dados_srag, agravo):
    gravar(dados_srag, estado(), [agravo])
    m = mapa(publico, agravo)
    assert {c: visto(m[c]) for c in (BV, BONFIM, PACARAIMA, CARACARAI)} == {
        BV: 35, BONFIM: 9, PACARAIMA: "menos de 5", CARACARAI: "menos de 5"}
    assert m[PACARAIMA]["incidencia"] is None and m[PACARAIMA]["incidencia_suavizada"] is None
    assert m[BV]["incidencia"] and m[BV]["incidencia_suavizada"] is None
    escondidos = [x["municipio"] for x in m.values() if x["casos"] is None]
    assert [x["municipio"] for x in m.values()][-len(escondidos):] == sorted(escondidos)


def test_um_so_municipio_pequeno_esconde_outro(publico, dados_srag):
    gravar(dados_srag, ficha(BV, 35) + ficha(BONFIM, 9) + ficha(PACARAIMA, 2), ["SIFC"])
    m = mapa(publico, "SIFC")
    assert (visto(m[BV]), visto(m[BONFIM]), visto(m[PACARAIMA]), visto(m[CARACARAI])) == (35, "não mostrado", "menos de 5", 0)
    # sem outro município para esconder junto, nenhum aparece, nem os zeros
    gravar(dados_srag, ficha(PACARAIMA, 2), ["SIFC"])
    assert {visto(x) for x in mapa(publico, "SIFC").values()} == {"não mostrado"}


# ---------------------------------------------------------------- teste adversarial: todas as rotas
def _rotas(c, agravo):
    """Endereços que o navegador ou um robô pode pedir para o agravo, sem os filtros."""
    vs = c.get(f"/api/variaveis?agravo={agravo}").json()
    return ["visao?", "mapa?", "perfil?", "qualidade?", "atencao?", "registros?", "tabulacao?linha=mun&coluna=faixa&",
            "tabulacao/exportar?linha=mun&coluna=faixa&", "variaveis?",
            *[f"exportar?formato={f}&" for f in ("municipios", "regionais", "xlsx", "csv", "csv_completo", "unidades")],
            *[f"variavel?id={v['id']}&" for v in vs]]


def _recortes(c):
    """Sem município, cada município pequeno, todos juntos, vários e cada regional."""
    meta = c.get("/api/meta").json()
    regs = {}
    for m in meta["municipios"]:
        regs.setdefault(m["regional_cod"], []).append(m["cod6"])
    return ["", BV, BONFIM, PACARAIMA, CARACARAI, f"{BV},{PACARAIMA}", f"{PACARAIMA},{CARACARAI}", f"{PACARAIMA},{PACARAIMA}",
            "999999", ",".join(m["cod6"] for m in meta["municipios"]), *[",".join(r) for r in regs.values()]]


FILTROS = [Q, "ini=2016&fim=2024", f"{Q}&contagem=todas", f"{Q}&local=not", f"{Q}&sexo=Feminino&faixa=30-39",
           f"{Q}&ufs=RR&semini=20&semfim=30"]


def _tudo(c, agravo):
    """Todas as respostas, por endereço. Todas as rotas em cada recorte, e as que mostram casos também em cada filtro."""
    recortes, r = _recortes(c), {}
    com_filtro = [x for x in _rotas(c, agravo) if x.startswith(("visao", "mapa", "perfil", "qualidade", "exportar?formato=mun"))]
    pedidos = [*itertools.product(_rotas(c, agravo), recortes[:3], FILTROS[:1]), *itertools.product(com_filtro, recortes, FILTROS)]
    for rota, mun, q in pedidos:
        url = f"/api/{rota}agravo={agravo}&{q}&mun={mun}"
        resp = c.get(url)
        assert resp.status_code in (200, 400, 403, 404), (url, resp.text)
        r[url] = resp.text
    return r


@pytest.mark.parametrize("agravo", ["SIFA", "HIVG"])  # com e sem confirmação; as rotas são as mesmas nos nove
def test_adversarial_nenhuma_resposta_muda_com_o_numero_escondido(publico, dados_srag, agravo):
    """Troca fichas entre municípios escondidos sem mudar o total do estado. Se um número, taxa, posição, texto ou nível
    dependesse do que está escondido, alguma resposta mudaria. Como o conjunto inteiro sai igual, quem cruzar rotas
    diferentes com os mesmos filtros também não separa um caso do outro."""
    respostas = []
    for a, b in ((3, 2), (1, 4)):
        gravar(dados_srag, estado(a, b), [agravo])
        respostas.append(_tudo(publico, agravo))
    for outra in respostas[1:]:
        assert [u for u, t in outra.items() if t != respostas[0][u]] == []
    # a troca é mesmo visível nos dados: sem a proteção, o teste pegaria
    assert cq.por_municipio(cq.Filtro(agravo, 2024, 2024)).set_index("cod6")["casos"][PACARAIMA] == 1


def test_adversarial_municipio_escondido_como_complemento(publico, dados_srag):
    respostas = []
    for a, b in ((9, 2), (8, 3)):
        gravar(dados_srag, ficha(BV, 35) + ficha(BONFIM, a) + ficha(PACARAIMA, b), ["AIDA"])
        respostas.append(_tudo(publico, "AIDA"))
    assert respostas[0] == respostas[1]


def _numeros(x, caminho=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from _numeros(v, f"{caminho}/{k}")
    elif isinstance(x, list):
        for v in x:
            yield from _numeros(v, caminho)
    elif isinstance(x, int | float) and not isinstance(x, bool):
        yield caminho, x


@pytest.mark.parametrize("agravo", ["SIFA", "HIVG"])
def test_adversarial_recorte_municipal_nao_tem_numero_pequeno(publico, dados_srag, agravo):
    """Com município ou regional, os únicos números de casos são totais de 5 ou mais (ou zero), iguais aos do mapa."""
    gravar(dados_srag, estado(), [agravo])
    neutros = {"/indicadores/n_anos", "/indicadores/hosp_informado", "/municipios/populacao", "/municipios/incidencia",
               "/indicadores/incidencia"}
    for q, mun in itertools.product(FILTROS, [m for m in _recortes(publico) if m]):
        for rota in ("visao", "mapa", "perfil", "qualidade", "atencao"):
            url = f"/api/{rota}?agravo={agravo}&{q}&mun={mun}"
            for caminho, n in _numeros(publico.get(url).json()):
                if caminho not in neutros and not caminho.startswith(("/semana", "/itens")):
                    assert n == 0 or n >= 5, (url, caminho, n)
        assert publico.get(f"/api/atencao?agravo={agravo}&{q}&mun={mun}").json()["itens"] == []


@pytest.mark.parametrize("q", FILTROS)
def test_planilha_repete_o_mapa(publico, dados_srag, q):
    gravar(dados_srag, estado(), ["SIFA"])
    m = {x["municipio"]: x for x in mapa(publico, "SIFA", q).values()}
    r = publico.get(f"/api/exportar?agravo=SIFA&{q}&formato=municipios")
    linhas = list(csv.DictReader(io.StringIO(r.content.decode("utf-8-sig")), delimiter=";"))
    assert {x["Município"]: x["Casos"] for x in linhas} == {n: str(visto(x)) for n, x in m.items()}
    assert not {c for c in linhas[0] if "suavizada" in c or "Óbito" in c}
    inc = next(c for c in linhas[0] if c.startswith("Incidência"))
    assert all(x[inc] == "" for x in linhas if not x["Casos"].isdigit())
    r = publico.get(f"/api/exportar?agravo=SIFA&{q}&formato=regionais")
    assert r.status_code == 400 and "privacidade" in r.json()["erro"]


def test_escolher_municipio_so_repete_o_mapa_do_estado(publico, dados_srag):
    gravar(dados_srag, estado(), ["SIFA"])
    todos = mapa(publico, "SIFA")
    for mun in (BV, BONFIM, PACARAIMA, CARACARAI):
        um = mapa(publico, "SIFA", f"{Q}&mun={mun}")
        assert um == {mun: todos[mun]}
        ind = publico.get(f"/api/visao?agravo=SIFA&{Q}&mun={mun}").json()["indicadores"]
        assert (ind["confirmados"] or ind["ocultos"]["confirmados"]) == visto(todos[mun])
        assert ind["incidencia"] == pytest.approx(todos[mun]["incidencia"])
        assert ind["notificacoes"] is None and ind["variacao"] is None and ind["ultima_notificacao"] is None
    # a soma de um grupo com alguém escondido não aparece; a de um grupo todo à mostra, sim
    def total(muns):
        return publico.get(f"/api/visao?agravo=SIFA&{Q}&mun={muns}").json()["indicadores"]["casos"]
    assert total(f"{BV},{PACARAIMA}") is None and total(f"{BV},{BONFIM}") == 44


def test_ficha_com_uf_e_municipio_trocados_nao_da_numero_pequeno(publico, dados_srag):
    # UF de Roraima e município de Manaus: contar direto daria 2, ou 102 - 100
    gravar(dados_srag, ficha(BV, 100) + ficha("130260", 2, SG_UF="14"), ["HIVA"])
    for mun in ("130260", f"{BV},130260", "999999"):
        ind = publico.get(f"/api/visao?agravo=HIVA&{Q}&ufs=RR&mun={mun}").json()["indicadores"]
        assert ind["casos"] is None and ind["ocultos"]["casos"] == "não mostrado"


def test_df_nao_sai_nem_pela_diferenca_com_a_outra_uf(publico, dados_srag):
    gravar(dados_srag, estado() + ficha("530010", 3), ["HIVA"], ufs=("DF", "RR"))
    assert visto(mapa(publico)["530010"]) == "menos de 5"
    for q in (Q, f"{Q}&ufs=DF,RR"):
        d = publico.get(f"/api/visao?agravo=HIVA&{q}").json()
        assert d["indicadores"]["casos"] is None and d["ano"] is None and d["semana"] is None
        assert publico.get(f"/api/perfil?agravo=HIVA&{q}").json()["piramide"] is None
        assert publico.get(f"/api/qualidade?agravo=HIVA&{q}").json()["notificacoes"] is None
    assert publico.get(f"/api/visao?agravo=HIVA&{Q}&ufs=DF").json()["indicadores"]["ocultos"]["casos"] == "menos de 5"
    assert publico.get(f"/api/visao?agravo=HIVA&{Q}&ufs=RR").json()["indicadores"]["casos"] == 49
    # com 5 ou mais no DF não há o que esconder nele
    gravar(dados_srag, estado() + ficha("530010", 7), ["HIVA"], ufs=("DF", "RR"))
    assert publico.get(f"/api/visao?agravo=HIVA&{Q}").json()["indicadores"]["casos"] == 56
    assert mapa(publico)["530010"]["casos"] == 7
    # a contagem que não foi escolhida também aparece no topo da visão geral
    gravar(dados_srag, estado() + ficha("530010", 5, CLASSI_FIN="8") + ficha("530010", 3), ["SIFA"], ufs=("DF", "RR"))
    assert publico.get(f"/api/visao?agravo=SIFA&{Q}&contagem=todas").json()["indicadores"]["confirmados"] is None


# ---------------------------------------------------------------- variáveis da ficha no recorte estadual
def _campos(agravo):
    return {v.campo: v for v in servicos.variaveis_da_ficha(agravo)}


@pytest.mark.parametrize("agravo", AGRAVOS)
def test_variaveis_da_ficha_sao_sensiveis_menos_as_basicas(agravo):
    exatas = {c for c in _campos(agravo) if not servicos.sensivel(agravo, c)}
    assert exatas <= {"NU_IDADE_N", "CS_SEXO", "CS_RACA", "CS_ESCOL_N", "CS_ZONA", "CLASSI_FIN"}
    assert {"NU_IDADE_N", "CS_SEXO", "CS_RACA"} <= exatas


@pytest.mark.parametrize("agravo, campo, cnv", [
    ("AIDA", "ANT_REL_CA", "clascatn.cnv"), ("AIDA", "ANT_DROGA", None), ("AIDA", "DEF_DIAGNO", None),
    ("HIVC", "ANT_CAT_EX", "clascatn.cnv"), ("HIVC", "IDADE_MAE", "iddetmaenet.cnv"), ("SIFA", "ID_OCUPA_N", "grupo1a.cnv"),
    ("SIFG", "TPESQPAR", None), ("SIFC", "EVO_DIAG_N", None), ("SIFC", "CRI_ABORTO", None)])
def test_quadro_que_repete_outro_nao_aparece(publico, dados_srag, agravo, campo, cnv):
    gravar(dados_srag, ficha(BV, 20, **{campo: "1"}) + ficha(BV, 9, **{campo: "2"}), [agravo])
    vs = [v for v in servicos.variaveis(agravo) if v.campo == campo and (cnv is None or v.cnv.lower() == cnv)]
    assert vs
    for v in vs:
        d = publico.get(f"/api/variavel?agravo={agravo}&{Q}&id={servicos.variaveis(agravo).index(v)}").json()
        assert d["valores"] == [] and "outro quadro" in d["aviso"] and "total" not in d


def test_resposta_rara_esconde_o_quadro_inteiro(publico, dados_srag):
    vid = next(i for i, v in enumerate(servicos.variaveis_da_ficha("HIVA")) if v.cnv.lower() == "cathiern.cnv")

    def quadro(raros):
        gravar(dados_srag, [f for n, c in ((40, "30"), (12, "10"), (raros, "70")) for f in ficha(BV, n, ANT_REL_CA=c)], ["HIVA"])
        i = servicos.variaveis("HIVA").index(servicos.variaveis_da_ficha("HIVA")[vid])
        return publico.get(f"/api/variavel?agravo=HIVA&{Q}&id={i}").json()
    d = quadro(2)
    assert d["valores"] == [] and "total" not in d and "de 1 a 4 casos" in d["aviso"]
    assert {r["valor"]: r["casos"] for r in quadro(6)["valores"]} == {
        "Heterossexual": 40, "Homossexual": 12, "Acid.Mat.Biológico": 6}


@pytest.mark.parametrize("agravo", AGRAVOS)
def test_adversarial_resposta_rara_nao_sai_cruzando_os_quadros_do_estado(publico, dados_srag, agravo):
    """12 homens com gestante "Não se aplica" e poucas gestantes: a pirâmide dá os 12, e o resto da conta não pode sair.
    Mudar o número raro, com o total e os quadros exatos iguais, não muda nenhuma resposta."""
    respostas = []
    for n in (1, 2, 3, 4):
        raro = {"CS_GESTANT": "1", "EVOLUCAO": "2", "CRITERIO": "3", "TPESQPAR": "4", "TRATPARC": "2", "ANT_REL_CA": "70"}
        comum = {"CRITERIO": "1", "TPESQPAR": "1", "TRATPARC": "1", "ANT_REL_CA": "30"}
        gravar(dados_srag, ficha(BV, 12, CS_SEXO="M", CS_GESTANT="6", **comum) + ficha(BV, 44 - n, **comum)
               + ficha(BV, n, **raro), [agravo])
        respostas.append({r: publico.get(f"/api/{r}agravo={agravo}&{Q}{x}").text for r in _rotas(publico, agravo)
                          for x in ("", "&contagem=todas")})
    assert all(r == respostas[0] for r in respostas)


# ---------------------------------------------------------------- o que não muda
def test_estado_continua_exato(publico, dados_srag):
    gravar(dados_srag, estado(), ["SIFA"])
    d = publico.get(f"/api/visao?agravo=SIFA&{Q}").json()
    assert d["indicadores"]["casos"] == 49 and d["ano"][0]["casos"] == 49 and d["semana"] and d["contagens_ocultas"] is False
    assert publico.get("/api/meta").json()["agravos"][0]["total_protegido"] is True


def test_atencao_do_estado_sem_a_lista_de_municipios(publico, dados_srag):
    gravar(dados_srag, estado(), ["HIVA"])
    d = publico.get("/api/atencao?agravo=HIVA").json()
    assert [i["agravo"] for i in d["itens"]] == ["HIVA"] and d["itens"][0]["municipios_acima"] == []
    assert d["nao_mostrados"] == []
    assert publico.get(f"/api/atencao?agravo=HIVA&mun={BV}").json()["nao_mostrados"] == ["HIV em adultos"]


def test_painel_instalado_continua_exato(local, dados_srag):
    gravar(dados_srag, estado(), ["SIFA"])
    m = mapa(local, "SIFA")
    assert (m[PACARAIMA]["casos"], m[CARACARAI]["casos"]) == (3, 2) and "oculto" not in m[PACARAIMA]
    assert m[PACARAIMA]["incidencia"] and m[PACARAIMA]["incidencia_suavizada"]
    d = local.get(f"/api/visao?agravo=SIFA&{Q}&mun={PACARAIMA}").json()
    assert d["indicadores"]["casos"] == 3 and d["ano"][0]["casos"] == 3 and d["semana"] and "ocultos" not in d["indicadores"]
    assert local.get(f"/api/exportar?agravo=SIFA&{Q}&formato=regionais").status_code == 200
    assert local.get("/api/meta").json()["agravos"][0]["total_protegido"] is False


def test_outro_agravo_continua_exato_no_site(publico, dados_srag):
    gravar(dados_srag, estado(), ["DENG"])
    m = mapa(publico, "DENG", f"{Q}&contagem=todas")
    assert m[PACARAIMA]["casos"] == 3 and "oculto" not in m[PACARAIMA]
    assert publico.get(f"/api/mapa?agravo=DENG&{Q}").json()["regionais"]


# ---------------------------------------------------------------- um só município com casos: os números do estado são os dele
QUEBRAS = [ficha(BV, 2, 2023) + ficha(BV, 6), ficha(BV, 2, CS_SEXO="M") + ficha(BV, 6),
           ficha(BV, 3) + ficha(BV, 5, CLASSI_FIN="2"), ficha(BV, 2, CS_RACA="1") + ficha(BV, 6)]


@pytest.mark.parametrize("fichas", QUEBRAS)
def test_adversarial_um_so_municipio_com_casos_nao_e_identificado(publico, dados_srag, fichas):
    """Se os zeros dos outros aparecessem, o ano, o sexo ou a confirmação do estado seriam os do município.
    Com as mesmas fichas em outro município, nenhuma resposta do estado muda."""
    respostas = []
    for mun in (BV, BONFIM):
        gravar(dados_srag, [{**f, "ID_MN_RESI": mun, "ID_MUNICIP": mun} for f in fichas], ["SIFA"])
        respostas.append({(r, q): publico.get(f"/api/{r}agravo=SIFA&{q}").text for r in _rotas(publico, "SIFA")
                          for q in ("ini=2023&fim=2024", "ini=2023&fim=2024&contagem=todas", f"{Q}&contagem=todas")})
    assert respostas[0] == respostas[1]


@pytest.mark.parametrize("fichas", QUEBRAS)
def test_df_com_outra_uf_sem_casos_segue_a_regra_do_df(publico, dados_srag, fichas):
    df = {"ID_MN_RESI": "530010", "ID_MUNICIP": "530010", "SG_UF": "53", "SG_UF_NOT": "53"}
    gravar(dados_srag, [{**f, **df} for f in fichas], ["SIFA"], ufs=("DF", "RR"))
    q = "agravo=SIFA&ini=2023&fim=2024&contagem=todas&ufs=DF,RR"
    d = publico.get(f"/api/visao?{q}").json()
    assert d["indicadores"]["casos"] == 8 and d["indicadores"]["confirmados"] is None
    assert d["ano"] is None and d["semana"] is None and d["mes"] is None
    assert publico.get(f"/api/perfil?{q}").json()["piramide"] is None
    assert publico.get(f"/api/qualidade?{q}").json()["notificacoes"] is None


@pytest.mark.parametrize("no_df, fora", [(3, True), (9, False)])
def test_atencao_segue_a_regra_do_df_por_agravo(publico, dados_srag, no_df, fora):
    # o agravo e o período da URL são outros: vale o agravo de cada linha, no ano da semana mostrada
    gravar(dados_srag, estado() + ficha("530010", no_df), ["DENG", "HIVC"], ufs=("DF", "RR"))
    d = publico.get("/api/atencao?agravo=DENG&ini=2016&fim=2016&ufs=DF,RR").json()
    assert sorted(i["agravo"] for i in d["itens"]) == (["DENG"] if fora else ["DENG", "HIVC"])
    assert d["nao_mostrados"] == (["HIV em crianças"] if fora else [])
    gravar(dados_srag, ficha("530010", no_df), ["DENG", "HIVC"], ufs=("DF", "RR"))
    assert publico.get("/api/atencao?agravo=DENG&ufs=DF,RR").json()["nao_mostrados"] == ["HIV em crianças"]
