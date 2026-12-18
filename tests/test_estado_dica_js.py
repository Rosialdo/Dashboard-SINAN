"""Estado da dica flutuante (web/js/nucleo/estado-dica.js), rodado com o node como o test_faixas_js.py.

Critério 1.4.13 do WCAG: abre com o foco ou o mouse, continua aberta com o mouse sobre ela e fecha com Esc.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

RAIZ = Path(__file__).parents[1]
FONTE = RAIZ / "web/js/nucleo/estado-dica.js"
pytestmark = pytest.mark.skipif(not shutil.which("node") and not os.environ.get("CI"), reason="node não instalado")


@pytest.fixture(scope="module")
def js(tmp_path_factory):
    destino = tmp_path_factory.mktemp("js") / "estado-dica.mjs"
    destino.write_text(FONTE.read_text(encoding="utf-8"), encoding="utf-8")

    def rodar(expr: str):
        codigo = f'import {{ alvoDaDica, juntarId, tirarId }} from "{destino.as_uri()}"; console.log(JSON.stringify({expr}));'
        r = subprocess.run(["node", "--input-type=module", "-e", codigo], capture_output=True, text=True, check=True)
        return json.loads(r.stdout)
    return rodar


def test_modulo_nao_importa_nada():
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_modulo_nao_importa_nada():
    assert not re.search(r"^\s*import\b", FONTE.read_text(encoding="utf-8"), re.M)


def test_foco_abre(js):
    assert js('alvoDaDica({foco:"a",mouse:null,dispensada:false})') == "a"


def test_esc_fecha_mesmo_com_foco_e_mouse(js):
    assert js('alvoDaDica({foco:"a",mouse:"a",dispensada:true})') is None


def test_sem_foco_nem_mouse(js):
    assert js('alvoDaDica({foco:null,mouse:null,dispensada:false})') is None


def test_mouse_fora_nao_fecha_a_do_foco(js):
    assert js('alvoDaDica({foco:"a",mouse:null,dispensada:false})') == "a"


def test_mouse_em_outro_alvo_vence(js):
    assert js('alvoDaDica({foco:"a",mouse:"b",dispensada:false})') == "b"


def test_ids_preservados(js):
    assert js('juntarId("x", "tooltip")') == "x tooltip"
    assert js('juntarId("x tooltip", "tooltip")') == "x tooltip"
    assert js('tirarId("x tooltip", "tooltip")') == "x"
    assert js('tirarId("tooltip", "tooltip")') is None
    assert js('juntarId(null, "tooltip")') == "tooltip"
    assert js('tirarId(null, "tooltip")') is None
