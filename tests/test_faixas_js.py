"""Faixas de cor do mapa (web/js/nucleo/faixas.js), rodadas com o node.

O módulo é copiado para um .mjs: sem package.json com "type": "module", o Node anterior
ao 22.7 leria o .js como CommonJS e quebraria.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/faixas.js"
# sem node, pula; na integração contínua (CI definida), falha, para o algoritmo não ficar sem teste
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")


@pytest.fixture(scope="module")
def mod(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "faixas.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")
    return destino.as_uri()


@pytest.fixture
def js(mod):
    def rodar(expr: str):
        codigo = f'import {{ faixas, classe, tom }} from "{mod}"; console.log(JSON.stringify({expr}));'
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def f(*pares):
    return [{"min": a, "max": b} for a, b in pares]


def test_modulo_nao_importa_nada():
    # o teste roda o arquivo sozinho no node: um import (DOM, tema.js) o quebraria
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_zero_tem_faixa_propria_e_quantis_nos_positivos(js):
    assert js("faixas([0,0,1,2,3,4,5,6,7,8])") == f((0, 0), (1, 2), (3, 4), (5, 6), (7, 8))


def test_extremo_nao_achata_os_outros(js):
    assert js("faixas([1,2,3,4,5,6,7,8,9,1000])") == f((1, 2), (3, 4), (5, 6), (7, 8), (9, 1000))


def test_empates_ficam_na_mesma_faixa(js):
    assert js("faixas([1,1,1,1,1,1,2,9])") == f((1, 1), (2, 2), (9, 9))


def test_empate_grande_nao_gasta_as_faixas(js):
    # típico de dengue: muitos municípios com 1 caso; ainda assim saem 4 faixas
    assert js("faixas([0, ...Array(13).fill(1), 2, 9])") == f((0, 0), (1, 1), (2, 2), (9, 9))


def test_valores_iguais_e_vazio(js):
    assert js("faixas([3,3,3])") == f((3, 3))
    assert js("faixas([0,0])") == f((0, 0))
    assert js("faixas([])") == []


def test_decimais_da_incidencia(js):
    assert js("faixas([0.5,1.25,7.5,20.1,33.3])") == f((0.5, 0.5), (1.25, 1.25), (7.5, 7.5), (20.1, 20.1), (33.3, 33.3))


def test_classe(js):
    fx = "faixas([1,2,3,4,5,6,7,8,9,1000])"
    assert js(f"[classe({fx},1), classe({fx},2), classe({fx},9), classe({fx},1000), classe({fx},null), classe({fx},NaN)]") \
        == [0, 0, 4, 4, -1, -1]


def test_classe_acima_da_ultima_faixa_fica_na_ultima(js):
    assert js("[classe(faixas([1,2,3,4,5,6,7,8,9,1000]), 5000), classe([], 5)]") == [4, -1]


def test_tom(js):
    assert js("tom(faixas([0,0]), 0)") == 0      # semana sem casos: cor mais clara
    assert js("tom(faixas([3,3,3]), 0)") == 1    # um município com casos: cor cheia
    assert js("[tom(faixas([0,5]), 0), tom(faixas([0,5]), 1)]") == [0, 1]
