"""Pessoas indígenas, imigrantes e infecção fora do Brasil (ISSUES #51 e #116), só no modo local. Fichas inventadas."""

import json

import pandas as pd
import pytest
from starlette.testclient import TestClient

from sinan import agravos as cat
from sinan import config, processar
from sinan.api import cache, criar_app
from sinan.tabnet import ler_cnv

BOA_VISTA, PACARAIMA, BONFIM, MANAUS = "140010", "140045", "140015", "130260"

# (município de residência, de notificação, CS_RACA, COPAISINF, CLASSI_FIN, sexo)
FICHAS = [
    (PACARAIMA, BOA_VISTA, "5", "199", "10", "F"),
    (PACARAIMA, PACARAIMA, "5", "1", "10", "M"),
    (PACARAIMA, PACARAIMA, "4", "001", "10", "F"),   # Brasil com zeros à esquerda
    (PACARAIMA, PACARAIMA, "9", "0", "10", "M"),     # raça ignorada; país 0
    (BOA_VISTA, BOA_VISTA, "4", None, "10", "F"),    # país vazio
    (BOA_VISTA, BOA_VISTA, None, "  ", "10", "M"),   # raça vazia; país em branco
    (BOA_VISTA, BOA_VISTA, "1", "9999", "10", "F"),  # código que não está na tabela oficial
    (BOA_VISTA, BOA_VISTA, "5", "199", "5", "M"),    # descartado
    (None, BOA_VISTA, "5", "138", "10", "F"),        # sem município de residência
]


# respostas da pergunta "Imigrante" da ficha da tuberculose: 2 "Sim", 3 "Não" e 4 sem resposta
IMIGRANTE = ["1", "1", "2", "2", "2", "9", "0", None, " "]


def _gravar(raiz, fichas, ano=2024, sem=(), agravo="DENG", uf="14", imigrante=None):
    n = len(fichas)
    df = pd.DataFrame({
        "DT_NOTIFIC": [f"{ano}0110"] * n, "DT_SIN_PRI": [f"{ano}0108"] * n, "SG_UF": [uf] * n, "SG_UF_NOT": [uf] * n,
        "ID_MN_RESI": [f[0] for f in fichas], "ID_MUNICIP": [f[1] for f in fichas], "NU_IDADE_N": ["4030"] * n,
        "CS_RACA": [f[2] for f in fichas], "COPAISINF": [f[3] for f in fichas],
        "CLASSI_FIN": [f[4] for f in fichas], "CS_SEXO": [f[5] for f in fichas],
    }).drop(columns=list(sem))
    if imigrante:
        df["POP_IMIG"] = imigrante
    pasta = raiz / "parquet" / agravo
    pasta.mkdir(parents=True, exist_ok=True)
    # as colunas do arquivo e as calculadas, como no processamento de verdade
    pd.concat([df, processar.derivar(df, cat.obter(agravo), ano)], axis=1).to_parquet(pasta / f"{agravo}_{ano}.parquet")
    cache.limpar()


@pytest.fixture
def raiz(dados_srag):
    (dados_srag / "parquet").mkdir(parents=True, exist_ok=True)
    (dados_srag / "configuracao.json").write_text(
        json.dumps({**config.CONFIG_PADRAO, "ufs": ["RR"], "agravos": ["DENG"], "anos": [2024]}), encoding="utf-8")
    return dados_srag


def _perfil(consulta="", agravo="DENG", publico=False, monkeypatch=None):
    if publico:
        monkeypatch.setenv("SINAN_MODO", "publico")
        monkeypatch.setenv("SINAN_HOSTS", "painel.exemplo.br")
    with TestClient(criar_app(), base_url="https://painel.exemplo.br" if publico else "http://localhost:8501") as c:
        r = c.get(f"/api/perfil?agravo={agravo}{consulta}")
    assert r.status_code == 200, r.text
    return r.json()


def _linha(d, cod6):
    return next(m for m in d["recortes"]["indigenas"]["municipios"] if m["cod6"] == cod6)


def test_indigenas_total_sem_contar_nao_informado_na_base(raiz):
    _gravar(raiz, FICHAS)
    d = _perfil()
    i = d["recortes"]["indigenas"]
    assert i["total"] == {"casos": 8, "indigenas": 3, "base": 6, "pct": 50.0, "nao_informado": 2}
    assert i["total"]["casos"] == d["indicadores"]["casos"]  # descartado fora, como no resto da tela
    assert i["anos_sem_campo"] == []


def test_indigenas_por_municipio_fecha_com_o_total(raiz):
    _gravar(raiz, FICHAS)
    i = _perfil()["recortes"]["indigenas"]
    for campo in ("casos", "indigenas", "base", "nao_informado"):
        assert sum(m[campo] for m in i["municipios"]) == i["total"][campo]
    assert i["municipios"][0] == {"cod6": PACARAIMA, "municipio": "Pacaraima (RR)", "fronteira": True, "casos": 4,
                                  "indigenas": 2, "base": 3, "pct": 66.7, "nao_informado": 1}
    assert i["municipios"][1]["municipio"] == "Município não informado"
    # município da área sem nenhum caso aparece com zero e sem percentual; empates em ordem de código
    assert _linha({"recortes": {"indigenas": i}}, BONFIM)["pct"] is None
    zeros = [m["cod6"] for m in i["municipios"] if not m["casos"]]
    assert BONFIM in zeros and zeros == sorted(zeros)


def test_fronteira_so_pelo_codigo_de_pacaraima_e_bonfim(raiz):
    _gravar(raiz, [*FICHAS, ("310810", BOA_VISTA, "4", "1", "10", "F")])  # Bonfim de Minas Gerais
    muns = _perfil()["recortes"]["indigenas"]["municipios"]
    assert "310810" in [m["cod6"] for m in muns]
    assert {m["cod6"] for m in muns if m["fronteira"]} == {PACARAIMA, BONFIM}


def test_fora_de_roraima_sem_destaque(raiz):
    _gravar(raiz, [(MANAUS, MANAUS, "5", "1", "10", "F")], uf="13")
    muns = _perfil("&ufs=AM")["recortes"]["indigenas"]["municipios"]
    assert MANAUS in [m["cod6"] for m in muns] and not any(m["fronteira"] for m in muns)


def test_pais_de_infeccao(raiz):
    _gravar(raiz, FICHAS)
    p = _perfil()["recortes"]["pais_infeccao"]
    # 0, vazio, em branco e código fora da tabela oficial: não informado, nunca Brasil
    assert p == {"casos": 8, "brasil": 2, "exterior": 2, "base": 4, "pct": 50.0, "nao_informado": 4, "anos_sem_campo": [],
                 "paises": [{"pais": "GUIANA", "casos": 1}, {"pais": "VENEZUELA", "casos": 1}]}
    assert p["brasil"] + p["exterior"] + p["nao_informado"] == p["casos"]


@pytest.mark.parametrize("consulta, indigenas, exterior", [
    ("&contagem=todas", 4, 3), ("&sexo=Masculino", 1, 0), (f"&mun={PACARAIMA}", 2, 1),
    (f"&local=not&mun={PACARAIMA}", 1, 0), ("&faixa=0-4", 0, 0), ("&semini=10&semfim=20", 0, 0), ("&ini=2023&fim=2023", 0, 0),
])
def test_respeita_os_filtros(raiz, consulta, indigenas, exterior):
    _gravar(raiz, FICHAS)
    r = _perfil(consulta)["recortes"]
    assert (r["indigenas"]["total"]["indigenas"], r["pais_infeccao"]["exterior"]) == (indigenas, exterior)


def test_municipio_escolhido_mostra_so_ele(raiz):
    _gravar(raiz, FICHAS)
    muns = _perfil(f"&mun={BONFIM}")["recortes"]["indigenas"]["municipios"]
    assert [(m["cod6"], m["casos"], m["pct"]) for m in muns] == [(BONFIM, 0, None)]


def test_ficha_sem_o_campo_nao_vira_zero(raiz):
    _gravar(raiz, FICHAS, sem=("CS_RACA", "COPAISINF"))
    assert _perfil()["recortes"] == {"indigenas": None, "imigrantes": None, "pais_infeccao": None}
    _gravar(raiz, FICHAS, sem=("COPAISINF",))
    r = _perfil()["recortes"]
    assert r["pais_infeccao"] is None and r["indigenas"]["total"]["indigenas"] == 3


@pytest.mark.parametrize("campo, chave", [("CS_RACA", "indigenas"), ("COPAISINF", "pais_infeccao")])
def test_periodo_sem_nenhum_ano_baixado(raiz, campo, chave):
    _gravar(raiz, FICHAS)
    r = _perfil("&ini=2023&fim=2023")["recortes"][chave]  # o campo existe na ficha: zero caso, sem erro
    assert (r["total"] if chave == "indigenas" else r)["casos"] == 0
    _gravar(raiz, FICHAS, sem=(campo,))
    r = _perfil("&ini=2023&fim=2023")["recortes"]
    assert r[chave] is None and [c for c, v in r.items() if v is None and c != "imigrantes"] == [chave]


def test_ano_sem_o_campo_fica_fora_da_conta(raiz):
    _gravar(raiz, FICHAS)
    _gravar(raiz, FICHAS, ano=2023, sem=("COPAISINF",))
    r = _perfil("&ini=2023&fim=2024")["recortes"]
    assert r["indigenas"]["total"]["casos"] == 16
    assert r["pais_infeccao"]["casos"] == 8 and r["pais_infeccao"]["anos_sem_campo"] == [2023]


@pytest.mark.parametrize("consulta", ["", f"&mun={PACARAIMA}", "&contagem=todas"])
def test_publicado_nao_entrega(raiz, monkeypatch, consulta):
    _gravar(raiz, FICHAS)
    local = _perfil(consulta)
    publico = _perfil(consulta, publico=True, monkeypatch=monkeypatch)
    assert "recortes" in local and "recortes" not in publico
    assert publico["raca"] == local["raca"]  # o quadro que já existia não muda


def test_imigrantes_na_tuberculose(raiz):
    _gravar(raiz, FICHAS, agravo="TUBE", imigrante=IMIGRANTE)
    d = _perfil(agravo="TUBE")
    # 9, 0, vazio e em branco: não informado, fora da base
    assert d["recortes"]["imigrantes"] == {"casos": 9, "imigrantes": 2, "base": 5, "pct": 40.0, "nao_informado": 4,
                                           "anos_sem_campo": []}
    assert d["indicadores"]["casos"] == 9
    assert _perfil(f"&mun={PACARAIMA}", agravo="TUBE")["recortes"]["imigrantes"]["base"] == 4


def test_imigrantes_sem_nenhuma_resposta_nao_vira_zero_por_cento(raiz):
    _gravar(raiz, FICHAS, agravo="TUBE", imigrante=["0"] * 9)
    i = _perfil(agravo="TUBE")["recortes"]["imigrantes"]
    assert (i["base"], i["pct"], i["nao_informado"]) == (0, None, 9)


def test_imigrantes_so_onde_a_ficha_pergunta(raiz):
    _gravar(raiz, FICHAS)
    assert _perfil()["recortes"]["imigrantes"] is None
    _gravar(raiz, FICHAS, agravo="TUBE", imigrante=IMIGRANTE)
    _gravar(raiz, FICHAS, ano=2023, agravo="TUBE")
    i = _perfil("&ini=2023&fim=2024", agravo="TUBE")["recortes"]["imigrantes"]
    assert (i["casos"], i["anos_sem_campo"]) == (9, [2023])


@pytest.mark.parametrize("consulta", ["", f"&mun={PACARAIMA}"])
def test_publicado_nao_entrega_imigrantes(raiz, monkeypatch, consulta):
    _gravar(raiz, FICHAS, agravo="TUBE", imigrante=IMIGRANTE)
    assert "imigrantes" in json.dumps(_perfil(consulta, agravo="TUBE"))
    publico = json.dumps(_perfil(consulta, agravo="TUBE", publico=True, monkeypatch=monkeypatch))
    assert "imigra" not in publico.lower() and "recortes" not in publico


def test_pais_nao_informado_da_tabela_oficial_e_nomes_repetidos(raiz):
    # 489 é "NAo Informado" na própria tabela; 232 e 487 são "MACAU" e "Macau"
    _gravar(raiz, [(BOA_VISTA, BOA_VISTA, "4", pais, "10", "F") for pais in ("489", "000", "232", "487", "1")])
    p = _perfil()["recortes"]["pais_infeccao"]
    assert p["paises"] == [{"pais": "MACAU", "casos": 2}]
    assert (p["brasil"], p["exterior"], p["nao_informado"]) == (1, 2, 2)


def test_tabela_oficial_de_paises():
    conv = ler_cnv("paisnet.cnv")
    assert len(conv.regras) == 266 and len({cod for _, cod, _ in conv.regras}) == 266
    assert conv.mapear(pd.Series(["1", "138", "199", "9", "0", None])).tolist() == [
        "BRASIL", "VENEZUELA", "GUIANA", "SUIÇA", "Código 0", "Ign/Branco"]
