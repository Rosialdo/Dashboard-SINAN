"""Site publicado: população vulnerável, HIV e assuntos parecidos seguem a regra das variáveis sensíveis (ISSUE #123)."""

import re

import pytest
from starlette.testclient import TestClient

from sinan import agravos as cat
from sinan.api import servicos
from sinan.tabnet import ler_cnv
from tests.test_publicacao import _gravar, _quadro, publico_dengue  # noqa: F401

CAMPOS = {
    "TUBE": ["POP_LIBER", "INSTITUCIO", "POP_RUA", "BENEF_GOV", "POP_SAUDE", "HIV", "AGRAVAIDS", "ANT_RETRO",
             "AGRAVALCOO", "AGRAVDROGA", "AGRAVDOENC"],
    "LEIV": ["HIV"], "LTAN": ["CLI_CO_HIV"], "MENI": ["ANT_AIDS"],
    "ACBI": ["ANTI_HIV", "FO_ANT_HIV", "AZT3TC", "AZT3TC_IND", "AZT3TC_NFV", "OUTRO_ARV"],
    "VIOL": ["PROC_HIV", "ORIENT_SEX", "IDENT_GEN", "REL_SEXUAL", "VIOL_MOTIV", "DEF_TRANS", "DEF_FISICA", "DEF_VISUAL",
             "DEF_AUDITI", "DEF_MENTAL", "DEF_OUT", "TRAN_MENT", "TRAN_COMP", "CONS_MENT", "CONS_COMP", "CONS_ESTRE",
             "AUTOR_ALCO"],
    "MENT": ["ALCOOL", "DROGAS", "PSICO_FARM"],
    **{a: ["MENTAL"] for a in ("DERM", "LER", "LERD", "PAIR")},
    **{a: ["ID_OCUPA_N"] for a in ("ZIKA", "DCRJ", "ESPO", "TOXC", "TOXG")},
}
PARES = [(a, c) for a, campos in CAMPOS.items() for c in campos]


@pytest.mark.parametrize("agravo, campo", PARES)
def test_campo_segue_a_regra_no_site_publicado_e_continua_exato_no_local(publico_dengue, dados_dengue, agravo, campo):  # noqa: F811
    from sinan.api import app
    poucos, muitos, outro = ("999995", "999991", "999992") if campo == "ID_OCUPA_N" else ("1", "2", "9")
    _gravar(dados_dengue, agravo, campo, {muitos: 40, outro: 12, poucos: 2})
    ids = [v["id"] for v in publico_dengue.get(f"/api/variaveis?agravo={agravo}").json() if v["campo"] == campo]
    assert ids
    with TestClient(app, base_url="http://localhost:8501") as local:
        for vid in ids:  # a ocupação tem duas variáveis na mesma ficha
            url = f"/api/variavel?agravo={agravo}&ini=2024&fim=2024&contagem=todas&id={vid}"
            v = publico_dengue.get(url).json()
            exatos = sorted(r["casos"] for r in local.get(url).json()["valores"])
            if v["rotulo_tabnet"] == "completitude Ocupação":  # junta os três códigos numa resposta só
                assert exatos == [54] and v["valores"] == [] and "total" not in v
            else:
                assert exatos == [2, 12, 40]
                assert sorted(str(n) for n in _quadro(v["valores"]).values()) == ["40", "menos de 5", "não mostrado"]
            for mun in ("140010", "140010,140045"):  # um município e uma regional, que chega como lista
                com_mun = publico_dengue.get(f"{url}&mun={mun}").json()
                assert com_mun["valores"] == [] and "privacidade" in com_mun["aviso"] and "total" not in com_mun
            assert sorted(r["casos"] for r in local.get(f"{url}&mun=140010").json()["valores"]) == exatos
        assert len(ids) == 1 or campo == "ID_OCUPA_N"


def test_os_dois_quadros_de_ocupacao_nao_entregam_o_numero_escondido(publico_dengue, dados_dengue):  # noqa: F811
    # o resumo mostraria 252 sem ocupação na lista oficial; menos 100, 60, 50 e 40 do outro quadro, sobrariam os 2 presos
    _gravar(dados_dengue, "ZIKA", "ID_OCUPA_N", {"999991": 100, "999992": 60, "999993": 50, "999994": 40, "999995": 2,
                                                 "225125": 12})
    url = "/api/variavel?agravo=ZIKA&ini=2024&fim=2024&contagem=todas&id="
    quadros = {v["rotulo"]: publico_dengue.get(f"{url}{v['id']}").json()
               for v in publico_dengue.get("/api/variaveis?agravo=ZIKA").json() if v["campo"] == "ID_OCUPA_N"}
    assert _quadro(quadros["Ocupação fora CBO"]["valores"])["Presidiário"] == "menos de 5"
    resumo = quadros["completitude Ocupação"]
    assert resumo["valores"] == [] and "total" not in resumo and "outro quadro" in resumo["aviso"]


def test_nenhum_campo_do_mesmo_assunto_ficou_de_fora():
    """Varre os rótulos oficiais: campo novo destes assuntos ou entra na lista ou vira exceção explicada em
    docs/plans/issue-123.md."""
    termos = re.compile(r"\bhiv|\baids|antirretro|\bARV\b|\bAZT|homossex|homofob|só com homens|transexual|orientação sexual"
                        r"|identidade g|\bdefic|\bdef\. |transtorno|\btrans (mental|comport)|doença mental|psiqui|psicof"
                        r"|\bálcool|\balcool|drogas (il|psico|de abuso)|presídio|presidiário|sit\. rua|situação de rua|\bPPL\b"
                        r"|imigrante|benefic|prof\. saúde", re.I)
    achados = {(a, v.campo) for a in cat.AGRAVOS for v in servicos.variaveis_da_ficha(a)
               if termos.search(" | ".join([v.rotulo, *ler_cnv(v.cnv).rotulos]))}
    assert set(PARES) - achados <= {("VIOL", "CONS_ESTRE")}  # "Conseq Estr Pós-Trau": abreviado demais para a busca
    fora = {(a, c) for a, c in achados if not servicos.sensivel(a, c)}
    assert fora == {("IEXO", "AGENTE_TOX"),  # "Drogas de abuso" é uma das respostas da pergunta principal da ficha
                    # paralisia flácida: viagem antes da deficiência motora, e o diagnóstico de quem não tinha a doença
                    ("PFAN", "ANT_30_DIA"), ("PFAN", "CON_DESCAR")}
