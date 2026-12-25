"""Nomes das unidades de saúde pelo CNES (ISSUE #52): tabela de referência e consulta."""

import importlib.util
import re
from pathlib import Path

import pandas as pd
import pytest

from sinan.config import ARQ_UNIDADES

RAIZ = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("gerar_referencias", RAIZ / "scripts" / "gerar_referencias.py")
gerar = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(gerar)


def test_tabela_so_tem_codigo_e_nome_sem_consultorios():
    origem = pd.DataFrame([
        ("27", "HOSPITAL  A ", "2062", "5"),
        ("19", "POSTO B", "1244", "2"),
        ("31", "FULANA DE TAL", "4000", "2"),             # pessoa física
        ("32", "BELTRANO", "2135", "36"),                 # empresário individual
        ("33", "CONSULTORIO DE SICRANO", "2062", "22"),   # consultório isolado
        ("34", "FULANA DE TAL 12345678901", "2062", "36"),  # CPF no nome
        ("35", "FARMACIA 12345678000199", "2062", "43"),  # CNPJ é da empresa: fica
        ("36", None, "1244", "2"),
        ("37", "UNIDADE SEM TIPO", None, None),           # sem a natureza jurídica não dá para saber: fora
    ], columns=["CO_CNES", "NO_FANTASIA", "CO_NATUREZA_JUR", "TP_UNIDADE"])
    assert gerar.tabela_unidades(origem).to_dict("list") == {
        "cnes": ["0000019", "0000027", "0000035"], "nome": ["POSTO B", "HOSPITAL A", "FARMACIA 12345678000199"]}


@pytest.mark.parametrize("tipo", ["22", "36", "39"])  # consultório isolado, clínica, apoio a diagnóstico e terapia
def test_consultorio_e_clinica_particular_saem_e_publicos_ficam(tipo):
    naturezas = {"1": "2062", "2": "2240", "3": "1244", "4": "3999", "5": "8885"}  # 1xxx pública, 3xxx sem fins lucrativos
    origem = pd.DataFrame([(c, f"CLINICA {c}", n, tipo) for c, n in naturezas.items()],
                          columns=["CO_CNES", "NO_FANTASIA", "CO_NATUREZA_JUR", "TP_UNIDADE"])
    assert gerar.tabela_unidades(origem)["cnes"].tolist() == ["0000003", "0000004"]


def test_arquivo_versionado():
    t = pd.read_csv(ARQ_UNIDADES, dtype=str, keep_default_na=False)
    assert list(t.columns) == ["cnes", "nome"]  # nada de telefone, endereço, CPF ou responsável
    assert 180_000 < len(t) < 250_000 and t["cnes"].is_unique and t["cnes"].str.fullmatch(r"\d{7}").all()
    assert not t["nome"].str.contains(r"(?<!\d)\d{11}(?!\d)|@").any()
    assert not t["nome"].str.match(r"\s*$|[=+\-@]").any()  # o Excel leria como fórmula
    assert t.set_index("cnes")["nome"]["2319659"] == "HOSPITAL GERAL DE RORAIMA HGR"


def test_fonte_e_data_documentadas():
    data = re.search(r"unidades_cnes\.csv\.gz.*?(\d\d/\d\d/\d{4})", (RAIZ / "README.md").read_text(encoding="utf-8"))
    assert data and data[1] in (RAIZ / "web/js/paginas/sobre.js").read_text(encoding="utf-8")
