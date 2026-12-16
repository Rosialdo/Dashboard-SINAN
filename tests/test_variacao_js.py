"""Texto da variação em relação ao ano anterior (web/js/nucleo/variacao.js), rodado com o node.

O módulo é copiado para um .mjs, como em test_faixas_js.py.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/variacao.js"
# sem node, pula; na integração contínua (CI definida), falha, para o texto não ficar sem teste
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")


@pytest.fixture(scope="module")
def mod(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "variacao.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")
    return destino.as_uri()


@pytest.fixture
def js(mod):
    def rodar(expr: str):
        codigo = f'import {{ textoVariacao }} from "{mod}"; console.log(JSON.stringify({expr}));'
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def test_modulo_nao_importa_nada():
    # o teste roda o arquivo sozinho no node: um import (DOM, util.js) o quebraria
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_aumento(js):
    assert js("textoVariacao(35.4, 2023)") == {"seta": "▲", "texto": "+35% em relação a 2023"}


def test_queda_usa_sinal_de_menos(js):
    assert js("textoVariacao(-12.6, 2023)") == {"seta": "▼", "texto": "−13% em relação a 2023"}


def test_arredonda_para_zero_e_igual(js):
    assert js("textoVariacao(0.4, 2023)") == {"seta": "", "texto": "igual a 2023"}
    assert js("textoVariacao(-0.4, 2023)") == {"seta": "", "texto": "igual a 2023"}


def test_milhar_no_formato_brasileiro(js):
    assert js("textoVariacao(1250, 2023)")["texto"] == "+1.250% em relação a 2023"


def test_sem_valor(js):
    assert js("textoVariacao(null, 2023)") is None
    assert js("textoVariacao(undefined, 2023)") is None
