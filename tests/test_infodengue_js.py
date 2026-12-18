"""Endereço do InfoDengue (web/js/nucleo/infodengue.js), rodado com o node como o test_link_js.py."""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/infodengue.js"
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")


@pytest.fixture(scope="module")
def js(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "infodengue.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")

    def rodar(expr: str):
        codigo = f'import {{ urlInfoDengue }} from "{destino.as_uri()}"; console.log(JSON.stringify({expr}));'
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def test_modulo_nao_importa_nada():
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


@pytest.mark.parametrize(("agravo", "doenca"), [("DENG", "dengue"), ("CHIK", "chikungunya"), ("ZIKA", "zika")])
def test_arboviroses(js, agravo, doenca):
    assert js(f"urlInfoDengue('{agravo}', '1400100')") == f"https://info.dengue.mat.br/alerta/1400100/{doenca}"


@pytest.mark.parametrize("args", ["'MALA', '1400100'", "'', '1400100'", "'DENG', ''", "'DENG', null",
                                  "'DENG', undefined", "'DENG', '140010'", "'DENG', '14001000'", "'DENG', '14001a0'"])
def test_sem_link(js, args):
    assert js(f"urlInfoDengue({args})") is None
