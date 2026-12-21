"""Unidade da incidência (web/js/nucleo/incidencia.js), rodado com o node.

O módulo é copiado para um .mjs, como em test_variacao_js.py.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/incidencia.js"
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")


@pytest.fixture(scope="module")
def js(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "incidencia.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")

    def rodar(expr: str):
        codigo = f'import {{ unidadeIncidencia }} from "{destino.as_uri()}"; console.log(JSON.stringify({expr}));'
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def test_modulo_nao_importa_nada():
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_sem_semanas_continua_igual(js):
    assert js("unidadeIncidencia({ini: 2024, fim: 2024, semini: null})") == "por 100 mil hab./ano"
    assert js("unidadeIncidencia({ini: 2024, fim: 2024, semini: null}, false)") == "por 100 mil hab."


def test_com_semanas_e_acumulada_nelas(js):
    # com semanas não é taxa anual: é a incidência acumulada no intervalo
    assert js("unidadeIncidencia({ini: 2024, fim: 2024, semini: 1, semfim: 20})") == "por 100 mil hab., semanas 1 a 20"
    assert js("unidadeIncidencia({ini: 2024, fim: 2024, semini: 5, semfim: 5}, false)") == "por 100 mil hab., semana 5"
    assert js("unidadeIncidencia({ini: 2023, fim: 2024, semini: 1, semfim: 20})") == \
        "por 100 mil hab., média por ano das semanas 1 a 20"
    assert js("unidadeIncidencia({ini: 2023, fim: 2024, semini: 5, semfim: 5})") == \
        "por 100 mil hab., média por ano da semana 5"
