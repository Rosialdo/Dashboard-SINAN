"""Catálogo de HIV, aids e sífilis: nome, rótulos oficiais e o que conta como caso (ISSUE #125)."""

import pandas as pd
import pytest

from sinan import agravos as cat
from sinan import processar
from sinan.tabnet import ler_def

NOMES = {"AIDA": "Aids em adultos", "AIDC": "Aids em crianças", "HIVA": "HIV em adultos", "HIVC": "HIV em crianças",
         "HIVE": "Crianças expostas ao HIV", "HIVG": "HIV em gestantes", "SIFA": "Sífilis adquirida",
         "SIFC": "Sífilis congênita", "SIFG": "Sífilis em gestantes"}


def _derivar(agravo, **campos):
    n = len(next(iter(campos.values())))
    base = {"DT_NOTIFIC": ["20220110"] * n, "SG_UF": ["14"] * n, "ID_MN_RESI": ["140010"] * n}
    return processar.derivar(pd.DataFrame({**base, **campos}), cat.obter(agravo), 2022)


def test_catalogo_tem_nome_e_rotulos_e_todos_sao_protegidos():
    assert {a: cat.nome(a) for a in NOMES} == NOMES
    assert NOMES.keys() == cat.TOTAL_PROTEGIDO
    assert all(ler_def(cat.obter(a).arquivo_def) for a in NOMES)


@pytest.mark.parametrize("agravo", sorted(NOMES.keys() - {"SIFA"}))
def test_toda_ficha_conta_como_caso(agravo):
    assert _derivar(agravo, CLASSI_FIN=["1", "2", None])["confirmado"].all()


def test_sifilis_adquirida_so_conta_a_confirmada():
    d = _derivar("SIFA", CLASSI_FIN=["1", "2", "8", None], EVOLUCAO=["2", "1", "3", None])
    assert d["situacao"].tolist() == ["Confirmado", "Descartado", "Inconclusivo", "Em aberto/Ign."]
    assert d["confirmado"].tolist() == [True, False, False, False]
    assert d["obito"].tolist() == [True, False, False, False]


def test_sifilis_congenita_separa_aborto_e_natimorto_dos_obitos():
    d = _derivar("SIFC", EVOLUCAO=["1", "2", "3", "4", "5", "9"])
    assert d["evolucao_caso"].tolist() == ["Vivo", "Óbito por sífilis congênita", "Óbito por outras causas", "Aborto",
                                           "Natimorto", "Ign/Branco"]
    assert d["obito"].tolist() == [False, True, False, False, False, False]


@pytest.mark.parametrize("agravo", ["AIDA", "AIDC", "HIVA", "HIVC"])
def test_obito_por_aids_e_so_o_da_doenca(agravo):
    assert _derivar(agravo, EVOLUCAO=["1", "2", "3", None])["obito"].tolist() == [False, True, False, False]
